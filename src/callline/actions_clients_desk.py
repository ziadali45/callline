"""Clients-desk actions with cross-entity guards.

Account ownership, prospect activation, expiry flagging, and clean
contract/client exits. Each handler checks the records around its
target before moving anything, refusals carry stable codes, and the
action transaction leaves every record untouched on refusal.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "assign_account_manager",
    "clients",
    "Assign or replace the account manager of a live client",
    ref("client", "client"),
    text("manager"),
)
def assign_account_manager(ctx: ActionContext) -> dict[str, Any]:
    client = ctx.record("client", ctx.param("client"))
    ctx.require_status(
        client,
        ("prospect", "active", "suspended"),
        "client_churned",
        "a churned client has no account manager to assign",
    )
    manager = str(ctx.param("manager")).strip()
    ctx.require(bool(manager), "manager_blank", "the account manager name must not be blank")
    ctx.require(
        manager != client["account_manager"],
        "manager_unchanged",
        "that manager already owns this client",
    )
    live = ctx.tally(
        "SELECT COUNT(*) FROM contract WHERE client = ? AND status IN ('active','expiring')",
        (client["id"],),
    )
    seats = ctx.tally(
        "SELECT COALESCE(SUM(seat_commitment),0) FROM contract WHERE client = ? "
        "AND status IN ('active','expiring')",
        (client["id"],),
    )
    updated = ctx.update("client", client["id"], {"account_manager": manager})
    return {
        "client": updated["code"],
        "status": updated["status"],
        "previous_manager": client["account_manager"],
        "manager": manager,
        "live_contracts": live,
        "seats": seats,
    }


@action(
    "activate_prospect_with_contract",
    "clients",
    "Activate a prospect together with its draft contracts",
    ref("client", "client"),
)
def activate_prospect_with_contract(ctx: ActionContext) -> dict[str, Any]:
    client = ctx.record("client", ctx.param("client"))
    ctx.require_status(
        client, ("prospect",), "client_not_prospect", "only a prospect can be activated this way"
    )
    rows = ctx.store.conn.execute(
        "SELECT id FROM contract WHERE client = ? AND status = 'draft' ORDER BY id",
        (client["id"],),
    ).fetchall()
    ctx.require(bool(rows), "client_no_draft_contract", "the prospect has no draft contract")
    activated = [ctx.move("contract", row["id"], "active")["code"] for row in rows]
    seats = ctx.tally(
        "SELECT COALESCE(SUM(seat_commitment),0) FROM contract WHERE client = ? "
        "AND status IN ('active','expiring')",
        (client["id"],),
    )
    done = ctx.move("client", client["id"], "active")
    return {
        "client": done["code"],
        "status": done["status"],
        "activated_contracts": activated,
        "seats": seats,
    }
