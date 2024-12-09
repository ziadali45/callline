"""Clients insight actions with cross-entity guards.

Suspension checks open invoices, contract ending checks invoices,
rate-card supersession checks replacement, and credit-note voiding
checks application. Refusals write nothing.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "suspend_client_guard",
    "clients",
    "Suspend an active client with no overdue invoices",
    ref("client", "client"),
    text("reason"),
)
def suspend_client_guard(ctx: ActionContext) -> dict[str, Any]:
    client = ctx.record("client", ctx.param("client"))
    reason = ctx.reason("suspend_reason_short", "suspend reason is too short")
    ctx.require_status(client, ("active",), "client_not_active", "only active suspends")
    overdue = ctx.tally(
        "SELECT COUNT(*) FROM client_invoice i JOIN contract k ON k.id = i.contract "
        "WHERE k.client = ? AND i.status = 'overdue'",
        (client["id"],),
    )
    ctx.require(overdue == 0, "client_overdue_invoices", "client has overdue invoices")
    done = ctx.move("client", client["id"], "suspended", reason)
    return ctx.result_of(done, "client", "name", "status", overdue_invoices=overdue)


@action(
    "end_contract_guard",
    "clients",
    "End an expiring contract with no open invoices",
    ref("contract", "contract"),
    text("reason"),
)
def end_contract_guard(ctx: ActionContext) -> dict[str, Any]:
    contract = ctx.record("contract", ctx.param("contract"))
    reason = ctx.reason("end_reason_short", "end reason is too short")
    ctx.require_status(contract, ("expiring", "active"), "contract_not_live", "only live ends")
    open_invoices = ctx.tally(
        "SELECT COUNT(*) FROM client_invoice WHERE contract = ? AND status IN ('issued','overdue')",
        (contract["id"],),
    )
    ctx.require(open_invoices == 0, "contract_open_invoices", "contract has open invoices")
    done = ctx.move_through("contract", contract, "expiring", "ended", reason)
    return ctx.result_of(done, "contract", "name", "status", open_invoices=open_invoices)


@action(
    "supersede_rate_card_guard",
    "clients",
    "Supersede an active rate card",
    ref("rate_card", "rate_card"),
    text("reason"),
)
def supersede_rate_card_guard(ctx: ActionContext) -> dict[str, Any]:
    card = ctx.record("rate_card", ctx.param("rate_card"))
    reason = ctx.reason("supersede_reason_short", "supersede reason is too short")
    ctx.require_status(card, ("active",), "rate_card_not_active", "only active supersedes")
    done = ctx.move("rate_card", card["id"], "superseded", reason)
    return ctx.result_of(done, "rate_card", "name", "status", per_minute=done["per_minute"])


@action(
    "void_credit_note_guard",
    "clients",
    "Void an issued credit note",
    ref("credit_note", "credit_note"),
    text("reason"),
)
def void_credit_note_guard(ctx: ActionContext) -> dict[str, Any]:
    note = ctx.record("credit_note", ctx.param("credit_note"))
    reason = ctx.reason("void_reason_short", "void reason is too short")
    ctx.require_status(note, ("issued", "draft"), "credit_note_applied", "applied notes stay")
    done = ctx.move("credit_note", note["id"], "void", reason)
    return ctx.result_of(done, "credit_note", "status", amount=done["amount"])
