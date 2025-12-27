"""Finance review actions: timesheet approval and bonus payment.

Approval caps total hours for the period; payment requires the
agent to still be active when the bonus is paid.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import count, ref, text


@action(
    "approve_timesheet_review_guard",
    "finance",
    "Approve a submitted timesheet within the hours cap",
    ref("timesheet", "timesheet"),
    count("max_hours", minimum=1),
    text("reason"),
)
def approve_timesheet_review_guard(ctx: ActionContext) -> dict[str, Any]:
    sheet = ctx.record("timesheet", ctx.param("timesheet"))
    reason = ctx.reason("timesheet_reason_short")
    ctx.require_status(
        sheet, ("submitted",), "timesheet_not_submitted", "only a submitted sheet approves"
    )
    total = int(sheet["regular_hours"]) + int(sheet["overtime_hours"])
    ctx.require(
        total <= int(ctx.param("max_hours")),
        "timesheet_hours_above_cap",
        "timesheet hours exceed the approval cap",
    )
    done = ctx.move("timesheet", sheet["id"], "approved", reason)
    return ctx.result_of(done, "timesheet", "status", total_hours=total)


@action(
    "pay_bonus_review_guard",
    "finance",
    "Pay an approved bonus to an active agent",
    ref("bonus_award", "bonus_award"),
    text("reason"),
)
def pay_bonus_review_guard(ctx: ActionContext) -> dict[str, Any]:
    award = ctx.record("bonus_award", ctx.param("bonus_award"))
    reason = ctx.reason("bonus_pay_reason_short")
    ctx.require_status(
        award, ("approved",), "bonus_not_approved", "only an approved bonus can be paid"
    )
    agent = ctx.record("agent", award["agent"])
    ctx.require(agent["status"] == "active", "bonus_agent_inactive", "bonus agent is not active")
    done = ctx.move("bonus_award", award["id"], "paid", reason)
    return ctx.result_of(done, "bonus_award", "status", "amount")
