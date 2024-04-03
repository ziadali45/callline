"""Cross-entity validators, named from entity declarations.

A validator receives the merged record being written (on create, update,
transition, and import) plus the store, and refuses loudly with a typed
error. Validators run inside the write transaction, so capacity and
overlap checks re-read under the lock.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from callline import clock
from callline.errors import conflict, validation
from callline.registry import ENTITIES
from callline.specs import EntitySpec
from callline.store import Store

Record = dict[str, Any]


@dataclass
class ValidatorContext:
    store: Store
    spec: EntitySpec
    values: Record
    existing: Record | None = None

    def get(self, name: str) -> Any:
        return self.values.get(name)

    def fetch(self, entity: str, record_id: object) -> Record | None:
        if record_id is None:
            return None
        if entity not in ENTITIES:
            raise validation("unknown_entity", f"unknown entity {entity!r}")
        row = self.store.conn.execute(
            f"SELECT * FROM {entity} WHERE id = ?", (record_id,)
        ).fetchone()
        return dict(row) if row else None

    def tally(self, sql: str, params: tuple[object, ...]) -> int:
        row = self.store.conn.execute(sql, params).fetchone()
        return int(row[0] or 0)

    def refuse(self, code: str, message: str) -> None:
        raise conflict(code, message)


Validator = Callable[[ValidatorContext], None]
VALIDATORS: dict[str, Validator] = {}


def validator(name: str) -> Callable[[Validator], Validator]:
    def register(fn: Validator) -> Validator:
        if name in VALIDATORS:
            raise ValueError(f"duplicate validator {name}")
        VALIDATORS[name] = fn
        return fn

    return register


def run_validators(ctx: ValidatorContext) -> None:
    for name in ctx.spec.validators:
        fn = VALIDATORS.get(name)
        if fn is None:
            raise validation("unknown_validator", f"validator {name} is not registered")
        fn(ctx)


@validator("date_order")
def _date_order(ctx: ValidatorContext) -> None:
    pairs = (
        ("starts_on", "ends_on"),
        ("period_start", "period_end"),
        ("found_on", "due_on"),
        ("received_on", "due_on"),
        ("ordered_on", "expected_on"),
    )
    for start_name, end_name in pairs:
        start, end = ctx.get(start_name), ctx.get(end_name)
        if start and end and str(end) < str(start):
            ctx.refuse("date_order", f"{end_name} {end} is before {start_name} {start}")


@validator("invoice_math")
def _invoice_math(ctx: ValidatorContext) -> None:
    subtotal, tax, total = ctx.get("subtotal"), ctx.get("tax"), ctx.get("total")
    if None not in (subtotal, tax, total) and subtotal + tax != total:
        ctx.refuse("invoice_math", f"subtotal {subtotal} + tax {tax} != total {total}")


@validator("line_amount")
def _line_amount(ctx: ValidatorContext) -> None:
    quantity, unit, amount = ctx.get("quantity"), ctx.get("unit_price"), ctx.get("amount")
    if None not in (quantity, unit, amount) and quantity * unit != amount:
        ctx.refuse("line_amount", f"quantity {quantity} x unit {unit} != amount {amount}")


@validator("credit_cap")
def _credit_cap(ctx: ValidatorContext) -> None:
    invoice = ctx.fetch("client_invoice", ctx.get("invoice"))
    if invoice is None:
        return
    others = ctx.tally(
        "SELECT COALESCE(SUM(amount),0) FROM credit_note "
        "WHERE invoice = ? AND status IN ('issued','applied') AND id IS NOT ?",
        (invoice["id"], ctx.values.get("id")),
    )
    if others + int(ctx.get("amount") or 0) > int(invoice["total"]):
        ctx.refuse("credit_cap", "credit notes would exceed the invoice total")


@validator("rate_card_window")
def _rate_card_window(ctx: ValidatorContext) -> None:
    contract = ctx.fetch("contract", ctx.get("contract"))
    effective = ctx.get("effective_from")
    if (
        contract
        and effective
        and not (str(contract["starts_on"]) <= str(effective) <= str(contract["ends_on"]))
    ):
        ctx.refuse("rate_card_window", "rate card effective date is outside the contract")


def capacity_check(
    ctx: ValidatorContext,
    *,
    parent_entity: str,
    parent_field: str,
    limit_field: str,
    exempt_status: str,
    count_sql: str,
    code: str,
    message: str,
) -> None:
    parent = ctx.fetch(parent_entity, ctx.get(parent_field))
    if parent is None or ctx.get("status") == exempt_status:
        return
    taken = ctx.tally(count_sql, (parent["id"], ctx.values.get("id")))
    if taken + 1 > int(parent[limit_field]):
        ctx.refuse(code, message.format(code=parent["code"], limit=parent[limit_field]))


@validator("team_capacity")
def _team_capacity(ctx: ValidatorContext) -> None:
    capacity_check(
        ctx,
        parent_entity="team",
        parent_field="team",
        limit_field="max_size",
        exempt_status="left",
        count_sql=(
            "SELECT COUNT(*) FROM team_member WHERE team = ? AND status = 'active' AND id IS NOT ?"
        ),
        code="team_capacity",
        message="team {code} is at capacity {limit}",
    )


@validator("skill_dates")
def _skill_dates(ctx: ValidatorContext) -> None:
    certified, expires = ctx.get("certified_on"), ctx.get("expires_on")
    if certified and expires and str(expires) < str(certified):
        ctx.refuse("skill_dates", "skill expiry is before certification")


@validator("roster_overlap")
def _roster_overlap(ctx: ValidatorContext) -> None:
    if ctx.get("status") == "cancelled":
        return
    clash = ctx.tally(
        "SELECT COUNT(*) FROM roster_entry WHERE agent = ? AND work_date = ? "
        "AND status != 'cancelled' AND id IS NOT ?",
        (ctx.get("agent"), ctx.get("work_date"), ctx.values.get("id")),
    )
    if clash:
        ctx.refuse("roster_overlap", "agent already has a roster entry that day")


@validator("shift_window")
def _shift_window(ctx: ValidatorContext) -> None:
    starts, ends = ctx.get("starts_at"), ctx.get("ends_at")
    if starts and ends and str(ends) <= str(starts):
        ctx.refuse("shift_window", "shift end must be after its start")


@validator("shift_overlap")
def _shift_overlap(ctx: ValidatorContext) -> None:
    if ctx.get("status") in ("cancelled", "missed"):
        return
    clash = ctx.tally(
        "SELECT COUNT(*) FROM shift WHERE agent = ? AND status NOT IN ('cancelled','missed') "
        "AND starts_at < ? AND ends_at > ? AND id IS NOT ?",
        (ctx.get("agent"), ctx.get("ends_at"), ctx.get("starts_at"), ctx.values.get("id")),
    )
    if clash:
        ctx.refuse("shift_overlap", "agent already has an overlapping shift")


@validator("swap_parties")
def _swap_parties(ctx: ValidatorContext) -> None:
    if ctx.get("requester") == ctx.get("cover"):
        ctx.refuse("swap_parties", "shift swap cover must be a different agent")


@validator("leave_balance")
def _leave_balance(ctx: ValidatorContext) -> None:
    starts, ends, days = ctx.get("starts_on"), ctx.get("ends_on"), ctx.get("days")
    if starts and ends and days is not None:
        start_day, end_day = clock.parse_date(str(starts)), clock.parse_date(str(ends))
        if start_day and end_day:
            span = (end_day - start_day).days + 1
            if int(days) > span:
                ctx.refuse("leave_balance", f"leave days {days} exceed the {span}-day span")


@validator("overtime_cap")
def _overtime_cap(ctx: ValidatorContext) -> None:
    hours = ctx.get("hours")
    if hours is not None and int(hours) > 16:
        ctx.refuse("overtime_cap", "overtime is capped at 16 hours per day")
