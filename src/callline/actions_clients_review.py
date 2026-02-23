"""Clients review actions: settled-contract close and credit suspension.

Closing refuses while any invoice is still issued or overdue;
suspension requires live fees to exceed the credit limit, so the
review report and the action read the same exposure figures.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "close_contract_review_guard",
    "clients",
    "End a live contract once every invoice is settled",
    ref("contract", "contract"),
    text("reason"),
)
def close_contract_review_guard(ctx: ActionContext) -> dict[str, Any]:
    contract = ctx.record("contract", ctx.param("contract"))
    reason = ctx.reason("contract_close_reason_short")
    ctx.require_status(
        contract,
        ("active", "expiring"),
        "contract_not_live",
        "only a live contract can be closed",
    )
    open_invoices = ctx.tally(
        "SELECT COUNT(*) FROM client_invoice WHERE contract = ? AND status IN ('issued','overdue')",
        (contract["id"],),
    )
    ctx.require(
        open_invoices == 0,
        "contract_invoices_open",
        "contract still has issued or overdue invoices",
    )
    done = ctx.move_through("contract", contract, "expiring", "ended", reason)
    return ctx.result_of(done, "contract", "status", open_invoices=open_invoices)


@action(
    "suspend_client_credit_review_guard",
    "clients",
    "Suspend an active client whose live fees exceed its credit limit",
    ref("client", "client"),
    text("reason"),
)
def suspend_client_credit_review_guard(ctx: ActionContext) -> dict[str, Any]:
    client = ctx.record("client", ctx.param("client"))
    reason = ctx.reason("client_suspend_reason_short")
    ctx.require_status(
        client, ("active",), "client_not_active", "only an active client can be suspended"
    )
    live_fees = ctx.tally(
        "SELECT COALESCE(SUM(monthly_fee), 0) FROM contract WHERE client = ? "
        "AND status IN ('active','expiring')",
        (client["id"],),
    )
    ctx.require(
        live_fees > int(client["credit_limit"]),
        "client_within_credit",
        "live contract fees do not exceed the credit limit",
    )
    done = ctx.move("client", client["id"], "suspended", reason)
    return ctx.result_of(
        done, "client", "status", live_fees=live_fees, credit_limit=client["credit_limit"]
    )
