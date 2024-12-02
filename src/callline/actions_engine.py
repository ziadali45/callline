"""Transactional actions: named operations over several records.

An action handler receives an :class:`ActionContext` with the store,
actor, and typed parameters, and runs inside one write transaction.
Helpers here are the one home for the moves handlers repeat: fetching,
transitioning with a reason, and refusing with a stable code.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from typing import Any, NoReturn

from callline import records
from callline.errors import conflict, validation
from callline.registry import ENTITIES
from callline.specs import ActionSpec, ref, text
from callline.store import Store

Record = dict[str, Any]
ACTIONS: dict[str, ActionSpec] = {}
HANDLERS: dict[str, Callable[[ActionContext], dict[str, Any]]] = {}


@dataclass
class ActionContext:
    store: Store
    actor: str
    params: dict[str, Any]

    def param(self, name: str) -> Any:
        return self.params.get(name)

    def record(self, entity: str, key: object) -> Record:
        return records.get_record(self.store, entity, key)

    def move(self, entity: str, key: object, target: str, reason: str = "") -> Record:
        return records.transition_record(self.store, entity, key, target, self.actor, reason=reason)

    def move_through(
        self, entity: str, record: Record, via: str, target: str, reason: str = ""
    ) -> Record:
        """Walk via an intermediate status when not already past it."""
        if record["status"] not in (via, target):
            self.move(entity, record["id"], via)
        return self.move(entity, record["id"], target, reason)

    def _resolve_refs(self, entity: str, values: Record) -> Record:
        resolved = dict(values)
        for field in ENTITIES[entity].fields:
            value = resolved.get(field.name)
            if field.kind == "ref" and isinstance(value, str):
                resolved[field.name] = self.record(str(field.ref), value)["id"]
        return resolved

    def update(self, entity: str, key: object, values: Record) -> Record:
        return records.update_record(
            self.store, entity, key, self._resolve_refs(entity, values), self.actor
        )

    def create(self, entity: str, values: Record) -> Record:
        return records.create_record(
            self.store, entity, self._resolve_refs(entity, values), self.actor
        )

    def tally(self, sql: str, params: tuple[object, ...]) -> int:
        row = self.store.conn.execute(sql, params).fetchone()
        return int(row[0] or 0)

    def require_swap_current(self, swap: Record) -> Record:
        """The shift a swap names, refused when it changed hands since."""
        shift = self.record("shift", swap["shift"])
        self.require(
            shift["agent"] == swap["requester"],
            "swap_stale",
            "shift no longer belongs to the requester",
        )
        return shift

    def increment_and_move(
        self, entity: str, key: object, field: str, via: str, target: str
    ) -> Record:
        """Bump a counter field, then walk the record to its target status."""
        record = self.record(entity, key)
        self.update(entity, record["id"], {field: int(record[field]) + 1})
        return self.move_through(entity, record, via, target)

    def finish_swap(self, swap: Record) -> tuple[Record, Record]:
        """Reassign the swapped shift to its cover and complete the swap."""
        shift = self.require_swap_current(swap)
        self.update("shift", shift["id"], {"agent": swap["cover"]})
        done = self.move_through("shift_swap", swap, "approved", "completed")
        return done, shift

    def guarded_move(
        self,
        entity: str,
        key: object,
        allowed: tuple[str, ...],
        code: str,
        message: str,
        target: str,
        reason: str = "",
    ) -> tuple[Record, str]:
        """Move a record only from an allowed status; return it and its prior status."""
        record = self.record(entity, key)
        self.require_status(record, allowed, code, message)
        previous = str(record["status"])
        return self.move(entity, record["id"], target, reason), previous

    def reason(
        self,
        code: str,
        message: str = "a reason of at least eight characters is required",
        minimum: int = 8,
    ) -> str:
        """The stripped reason parameter, refused when too short."""
        reason = str(self.param("reason") or "").strip()
        self.require(len(reason) >= minimum, code, message)
        return reason

    def age_days(self, as_of: object, on: object) -> int:
        """Whole days from ``on`` to ``as_of`` (negative when future).

        Caller-supplied text that is not an ISO calendar date refuses
        with a stable code instead of raising a bare ValueError.
        """
        try:
            return (date.fromisoformat(str(as_of)) - date.fromisoformat(str(on))).days
        except ValueError:
            self.refuse("bad_date", "dates must be ISO calendar dates")

    def require_status(
        self, record: Record, allowed: tuple[str, ...], code: str, message: str
    ) -> None:
        self.require(record["status"] in allowed, code, message)

    def require_zero(self, sql: str, params: tuple[object, ...], code: str, message: str) -> None:
        self.require(self.tally(sql, params) == 0, code, message)

    def require_no_blockers(self, record: Record, checks: tuple[tuple[str, str, str], ...]) -> None:
        """Refuse while any blocker query counts rows for this record.

        Each check is (sql with one ``?`` for the record id, stable
        code, message); the first blocker found refuses the action.
        """
        for sql, code, message in checks:
            self.require_zero(sql, (record["id"],), code, message)

    def guarded(
        self,
        entity: str,
        param: str,
        *,
        allowed: tuple[str, ...],
        status_code: str,
        status_message: str,
        target: str,
        reason_code: str,
        reason_message: str = "a reason of at least eight characters is required",
        blockers: tuple[tuple[str, str, str], ...] = (),
        fields: tuple[str, ...] = (),
        tally_queries: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """One guarded move declared as data: status, blockers, result.

        The handler supplies only what differs; fetching, the reason
        guard, status and blocker refusals, the move, and the result
        shape (code, status, named fields, named tallies) live here.
        """
        record = self.record(entity, self.param(param))
        reason = self.reason(reason_code, reason_message)
        self.require_status(record, allowed, status_code, status_message)
        self.require_no_blockers(record, blockers)
        done = self.move(entity, record["id"], target, reason)
        result: dict[str, Any] = {param: done["code"], "status": done["status"]}
        result.update({field: done[field] for field in fields})
        result.update(self.tallies(record, tally_queries or {}))
        return result

    def tallies(self, record: Record, queries: dict[str, str]) -> dict[str, int]:
        """Named counts for one record, each query bound to its id."""
        return {name: self.tally(sql, (record["id"],)) for name, sql in queries.items()}

    def refuse(self, code: str, message: str) -> NoReturn:
        raise conflict(code, message)

    def require(self, condition: bool, code: str, message: str) -> None:
        if not condition:
            raise conflict(code, message)

    def guards(self, *checks: tuple[bool, str, str]) -> None:
        """Refuse on the first failing guard in a declared table.

        Each row is (condition, stable code, message); handlers declare
        their cross-entity guards as data instead of repeating the
        require call shape for every check.
        """
        for condition, code, message in checks:
            self.require(condition, code, message)

    def result_of(self, record: Record, key: str, *fields: str, **extra: Any) -> dict[str, Any]:
        """The standard action result: the record code under ``key``,
        then named fields copied from the record, then computed extras."""
        result: dict[str, Any] = {key: record["code"]}
        result.update({field: record[field] for field in fields})
        result.update(extra)
        return result


def _register(
    spec: ActionSpec,
) -> Callable[
    [Callable[[ActionContext], dict[str, Any]]], Callable[[ActionContext], dict[str, Any]]
]:
    def register(
        fn: Callable[[ActionContext], dict[str, Any]],
    ) -> Callable[[ActionContext], dict[str, Any]]:
        if spec.name in ACTIONS:
            raise ValueError(f"duplicate action {spec.name}")
        ACTIONS[spec.name] = spec
        HANDLERS[spec.name] = fn
        return fn

    return register


def action(
    name: str, group: str, title: str, *params: Any
) -> Callable[
    [Callable[[ActionContext], dict[str, Any]]], Callable[[ActionContext], dict[str, Any]]
]:
    """Declare an action: name, group, title, and parameter fields.

    The handler function below the decorator is the implementation;
    its registered name is the action name, derived not restated.
    """
    return _register(ActionSpec(name, group, title, params))


def action_or_fail(name: str) -> ActionSpec:
    spec = ACTIONS.get(name)
    if spec is None:
        raise validation("unknown_action", f"unknown action {name!r}")
    return spec


def run_action(store: Store, name: str, params: dict[str, Any], actor: str) -> dict[str, Any]:
    spec = action_or_fail(name)
    unknown = set(params) - {f.name for f in spec.params}
    if unknown:
        raise validation(
            "unknown_param", f"action {name} has no parameter(s): {', '.join(sorted(unknown))}"
        )
    for field in spec.params:
        value = params.get(field.name)
        if field.required and value is None:
            raise validation(
                "missing_param", f"action {name} needs --{field.name.replace('_', '-')}"
            )
        if value is None:
            continue
        if field.kind in ("int", "money", "pct"):
            if isinstance(value, bool) or not isinstance(value, int):
                raise validation(
                    "bad_param", f"action {name} parameter {field.name} must be an integer"
                )
            if field.minimum is not None and value < field.minimum:
                raise validation(
                    "out_of_range", f"action {name} parameter {field.name} is below {field.minimum}"
                )
            if field.maximum is not None and value > field.maximum:
                raise validation(
                    "out_of_range", f"action {name} parameter {field.name} exceeds {field.maximum}"
                )
            if abs(value) > 1_000_000_000_000:
                raise validation(
                    "out_of_range", f"action {name} parameter {field.name} is out of range"
                )
        elif field.kind == "choice" and value not in field.choices:
            raise validation(
                "bad_param", f"action {name} parameter {field.name} is not a valid choice"
            )
        elif field.kind == "flag" and not isinstance(value, bool):
            raise validation(
                "bad_param", f"action {name} parameter {field.name} must be true or false"
            )
        elif field.kind == "date" or (
            field.kind == "text"
            and (field.name == "as_of" or field.name.endswith(("_on", "_date", "_until")))
        ):
            try:
                date.fromisoformat(str(value))
            except ValueError:
                raise validation(
                    "bad_date", f"action {name} parameter {field.name} must be an ISO date"
                ) from None
    with store.write():
        result = HANDLERS[name](ActionContext(store, actor, params))
        store.audit(actor, "action", spec.group, None, name)
    return {"action": name, "result": result}


def move_action(
    spec: ActionSpec,
    entity: str,
    param: str,
    target: str,
    *,
    reason_param: str | None = None,
    result_fields: tuple[str, ...] = (),
) -> None:
    """Register a one-move action without a bespoke handler body."""

    def handler(ctx: ActionContext) -> dict[str, Any]:
        reason = str(ctx.param(reason_param) or "") if reason_param else ""
        record = ctx.move(entity, ctx.param(param), target, reason)
        result: dict[str, Any] = {param: record["code"]}
        for name in result_fields:
            result[name] = record[name]
        return result

    _register(spec)(handler)


def simple_move(
    name: str,
    group: str,
    help_text: str,
    entity: str,
    target: str,
    *,
    param: str | None = None,
    reason: bool = False,
    result_fields: tuple[str, ...] = (),
) -> None:
    """Register a one-move action deriving its spec from the move itself."""

    key = param or entity
    params = (ref(key, entity), text("reason")) if reason else (ref(key, entity),)
    move_action(
        ActionSpec(name, group, help_text, params),
        entity,
        key,
        target,
        reason_param="reason" if reason else None,
        result_fields=result_fields,
    )
