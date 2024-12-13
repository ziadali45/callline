"""Clients depth actions with cross-entity guards."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "activate_client_depth_guard",
    "clients",
    "Activate a prospect client",
    ref("client", "client"),
    text("reason"),
)
def activate_client_depth_guard(ctx: ActionContext) -> dict[str, Any]:
    client = ctx.record("client", ctx.param("client"))
    reason = ctx.reason("activate_reason_short", "activate reason is too short")
    ctx.require_status(
        client, ("prospect", "suspended"), "client_not_activatable", "client cannot activate"
    )
    done = ctx.move("client", client["id"], "active", reason)
    return ctx.result_of(done, "client", "name", "industry", "status")


@action(
    "activate_contract_depth_guard",
    "clients",
    "Activate a draft contract",
    ref("contract", "contract"),
    text("reason"),
)
def activate_contract_depth_guard(ctx: ActionContext) -> dict[str, Any]:
    contract = ctx.record("contract", ctx.param("contract"))
    reason = ctx.reason("activate_reason_short", "activate reason is too short")
    ctx.require_status(contract, ("draft",), "contract_not_draft", "only draft activates")
    client = ctx.record("client", contract["client"])
    ctx.require(client["status"] == "active", "client_not_active", "client is not active")
    done = ctx.move("contract", contract["id"], "active", reason)
    return ctx.result_of(done, "contract", "name", "status", monthly_fee=done["monthly_fee"])


@action(
    "activate_rate_card_depth_guard",
    "clients",
    "Activate a draft rate card",
    ref("rate_card", "rate_card"),
    text("reason"),
)
def activate_rate_card_depth_guard(ctx: ActionContext) -> dict[str, Any]:
    card = ctx.record("rate_card", ctx.param("rate_card"))
    reason = ctx.reason("activate_reason_short", "activate reason is too short")
    ctx.require_status(card, ("draft",), "rate_card_not_draft", "only draft activates")
    done = ctx.move("rate_card", card["id"], "active", reason)
    return ctx.result_of(done, "rate_card", "name", "status", per_minute=done["per_minute"])


@action(
    "issue_credit_note_guard",
    "clients",
    "Issue a draft credit note",
    ref("credit_note", "credit_note"),
    text("reason"),
)
def issue_credit_note_guard(ctx: ActionContext) -> dict[str, Any]:
    note = ctx.record("credit_note", ctx.param("credit_note"))
    reason = ctx.reason("issue_reason_short", "issue reason is too short")
    ctx.require_status(note, ("draft",), "credit_note_not_draft", "only draft issues")
    done = ctx.move("credit_note", note["id"], "issued", reason)
    return ctx.result_of(done, "credit_note", "status", amount=done["amount"])
