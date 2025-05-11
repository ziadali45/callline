"""Scheduling insight actions with cross-entity guards.

Shift cancellation checks start, swap rejection checks state,
absence closure checks verification, and holiday observation
checks date. Refusals write nothing.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import date_f, ref, text


@action(
    "cancel_shift_guard",
    "scheduling",
    "Cancel a scheduled shift",
    ref("shift", "shift"),
    text("reason"),
)
def cancel_shift_guard(ctx: ActionContext) -> dict[str, Any]:
    shift = ctx.record("shift", ctx.param("shift"))
    reason = ctx.reason("cancel_reason_short", "cancel reason is too short")
    ctx.require_status(shift, ("scheduled",), "shift_not_scheduled", "only scheduled cancels")
    done = ctx.move("shift", shift["id"], "cancelled", reason)
    return ctx.result_of(done, "shift", "status", "starts_at", agent=done["agent"])


@action(
    "reject_swap_guard",
    "scheduling",
    "Reject a requested shift swap",
    ref("swap", "shift_swap"),
    text("reason"),
)
def reject_swap_guard(ctx: ActionContext) -> dict[str, Any]:
    swap = ctx.record("shift_swap", ctx.param("swap"))
    reason = ctx.reason("reject_reason_short", "reject reason is too short")
    ctx.require_status(swap, ("requested", "approved"), "swap_finished", "swap already finished")
    done = ctx.move("shift_swap", swap["id"], "rejected", reason)
    return ctx.result_of(done, "swap", "status", cover=done["cover"])


@action(
    "close_absence_guard",
    "scheduling",
    "Close a verified absence",
    ref("absence", "absence"),
    text("reason"),
)
def close_absence_guard(ctx: ActionContext) -> dict[str, Any]:
    absence = ctx.record("absence", ctx.param("absence"))
    reason = ctx.reason("close_reason_short", "close reason is too short")
    ctx.require_status(absence, ("verified",), "absence_not_verified", "only verified closes")
    done = ctx.move("absence", absence["id"], "closed", reason)
    return ctx.result_of(done, "absence", "kind", "status", absence_date=done["absence_date"])


@action(
    "mark_holiday_observed_guard",
    "scheduling",
    "Observe a declared holiday",
    ref("holiday", "holiday"),
    date_f("as_of"),
)
def mark_holiday_observed_guard(ctx: ActionContext) -> dict[str, Any]:
    holiday = ctx.record("holiday", ctx.param("holiday"))
    ctx.require_status(holiday, ("declared",), "holiday_observed", "holiday already observed")
    ctx.require(
        str(ctx.param("as_of")) >= str(holiday["holiday_date"]),
        "holiday_not_due",
        "holiday date has not arrived",
    )
    done = ctx.move("holiday", holiday["id"], "observed")
    return ctx.result_of(done, "holiday", "name", "status", holiday_date=done["holiday_date"])
