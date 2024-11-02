"""Clients-desk actions with cross-entity guards.

Account ownership, prospect activation, expiry flagging, and clean
contract/client exits. Each handler checks the records around its
target before moving anything, refusals carry stable codes, and the
action transaction leaves every record untouched on refusal.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from callline.actions_engine import ActionContext, action
from callline.clock import parse_date
from callline.specs import count, ref, text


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


@action(
    "flag_expiring_contracts",
    "clients",
    "Flag a client's active contracts ending inside a window as expiring",
    ref("client", "client"),
    text("as_of"),
    count("window_days"),
)
def flag_expiring_contracts(ctx: ActionContext) -> dict[str, Any]:
    client = ctx.record("client", ctx.param("client"))
    ctx.require_status(
        client,
        ("active", "suspended"),
        "client_not_live",
        "only an active or suspended client has contracts to flag",
    )
    window = int(ctx.param("window_days"))
    ctx.require(1 <= window <= 180, "window_out_of_range", "window must be 1 to 180 days")
    as_of = parse_date(str(ctx.param("as_of")))
    if as_of is None:
        ctx.refuse("flag_bad_date", "as_of must be an ISO calendar date")
        raise AssertionError("unreachable")  # ctx.refuse always raises
    until = (as_of + timedelta(days=window)).isoformat()
    rows = ctx.store.conn.execute(
        "SELECT id, seat_commitment FROM contract WHERE client = ? AND status = 'active' "
        "AND ends_on BETWEEN ? AND ? ORDER BY ends_on, id",
        (client["id"], as_of.isoformat(), until),
    ).fetchall()
    ctx.require(bool(rows), "no_contracts_in_window", "no active contract ends inside the window")
    flagged = [ctx.move("contract", row["id"], "expiring")["code"] for row in rows]
    return {
        "client": client["code"],
        "as_of": as_of.isoformat(),
        "window_days": window,
        "until": until,
        "flagged_contracts": flagged,
        "seats": sum(int(row["seat_commitment"]) for row in rows),
    }


@action(
    "end_contract_cleanly",
    "clients",
    "End a live contract with no open invoices, closing its cards",
    ref("contract", "contract"),
    text("reason"),
)
def end_contract_cleanly(ctx: ActionContext) -> dict[str, Any]:
    contract = ctx.record("contract", ctx.param("contract"))
    ctx.require_status(
        contract,
        ("active", "expiring"),
        "contract_not_live",
        "only an active or expiring contract can be ended",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM client_invoice WHERE contract = ? "
        "AND status IN ('issued','overdue')",
        (contract["id"],),
        "contract_open_invoices",
        "issued or overdue invoices stand against this contract",
    )
    reason = str(ctx.param("reason"))
    cards = ctx.store.conn.execute(
        "SELECT id, status FROM rate_card WHERE contract = ? "
        "AND status IN ('draft','active') ORDER BY id",
        (contract["id"],),
    ).fetchall()
    superseded = []
    for row in cards:
        if row["status"] == "draft":
            ctx.move("rate_card", row["id"], "active")
        superseded.append(ctx.move("rate_card", row["id"], "superseded", reason)["code"])
    drafts = ctx.store.conn.execute(
        "SELECT id FROM client_invoice WHERE contract = ? AND status = 'draft' ORDER BY id",
        (contract["id"],),
    ).fetchall()
    voided = [ctx.move("client_invoice", row["id"], "void", reason)["code"] for row in drafts]
    ended = ctx.move_through("contract", contract, "expiring", "ended", reason)
    return {
        "contract": ended["code"],
        "status": ended["status"],
        "superseded_cards": superseded,
        "voided_draft_invoices": voided,
        "seats_released": ended["seat_commitment"],
        "service_hours_released": ended["service_hours"],
    }


@action(
    "churn_client_cleanly",
    "clients",
    "Churn a prospect or suspended client with nothing live or overdue",
    ref("client", "client"),
    text("reason"),
)
def churn_client_cleanly(ctx: ActionContext) -> dict[str, Any]:
    client = ctx.record("client", ctx.param("client"))
    ctx.require_status(
        client,
        ("prospect", "suspended"),
        "client_not_churnable",
        "only a prospect or suspended client can be churned",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM contract WHERE client = ? AND status IN ('active','expiring')",
        (client["id"],),
        "client_has_live_contracts",
        "live contracts stand against this client",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM client_invoice i JOIN contract k ON k.id = i.contract "
        "WHERE k.client = ? AND i.status = 'overdue'",
        (client["id"],),
        "client_has_overdue",
        "overdue invoices stand against this client",
    )
    reason = str(ctx.param("reason"))
    rows = ctx.store.conn.execute(
        "SELECT id, seat_commitment FROM contract WHERE client = ? AND status = 'draft' "
        "ORDER BY id",
        (client["id"],),
    ).fetchall()
    ended = [ctx.move("contract", row["id"], "ended", reason)["code"] for row in rows]
    churned = ctx.move_through("client", client, "suspended", "churned", reason) \
        if client["status"] == "suspended" else ctx.move("client", client["id"], "churned", reason)
    return {
        "client": churned["code"],
        "status": churned["status"],
        "previous_status": client["status"],
        "ended_draft_contracts": ended,
        "draft_seats_released": sum(int(row["seat_commitment"]) for row in rows),
    }
