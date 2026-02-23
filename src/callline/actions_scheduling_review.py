"""Scheduling review actions: overtime approval and shift cancellation.

Overtime approval refuses when the agent is absent that day;
cancellation refuses once a swap has been approved for the shift.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "approve_overtime_review_guard",
    "scheduling",
    "Approve overtime when the agent is not absent that day",
    ref("overtime_request", "overtime_request"),
    text("reason"),
)
def approve_overtime_review_guard(ctx: ActionContext) -> dict[str, Any]:
    request = ctx.record("overtime_request", ctx.param("overtime_request"))
    reason = ctx.reason("overtime_reason_short")
    ctx.require_status(
        request,
        ("requested",),
        "overtime_not_requested",
        "only a requested overtime entry can be approved",
    )
    absences = ctx.tally(
        "SELECT COUNT(*) FROM absence WHERE agent = ? AND absence_date = ? "
        "AND status IN ('reported','verified')",
        (request["agent"], request["work_date"]),
    )
    ctx.require(absences == 0, "overtime_agent_absent", "agent is absent on the work date")
    done = ctx.move("overtime_request", request["id"], "approved", reason)
    return ctx.result_of(done, "overtime_request", "status", "hours")


@action(
    "cancel_shift_review_guard",
    "scheduling",
    "Cancel a scheduled shift with no approved swap",
    ref("shift", "shift"),
    text("reason"),
)
def cancel_shift_review_guard(ctx: ActionContext) -> dict[str, Any]:
    shift = ctx.record("shift", ctx.param("shift"))
    reason = ctx.reason("shift_cancel_reason_short")
    ctx.require_status(
        shift, ("scheduled",), "shift_not_scheduled", "only a scheduled shift can be cancelled"
    )
    swaps = ctx.tally(
        "SELECT COUNT(*) FROM shift_swap WHERE shift = ? AND status IN ('approved','completed')",
        (shift["id"],),
    )
    ctx.require(swaps == 0, "shift_swap_approved", "shift already has an approved swap")
    done = ctx.move("shift", shift["id"], "cancelled", reason)
    return ctx.result_of(done, "shift", "status", approved_swaps=swaps)
