"""Scheduling depth actions with cross-entity guards."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "start_shift_guard",
    "scheduling",
    "Start a scheduled shift",
    ref("shift", "shift"),
    text("reason"),
)
def start_shift_guard(ctx: ActionContext) -> dict[str, Any]:
    shift = ctx.record("shift", ctx.param("shift"))
    reason = ctx.reason("start_reason_short", "start reason is too short")
    ctx.require_status(shift, ("scheduled",), "shift_not_scheduled", "only scheduled starts")
    done = ctx.move("shift", shift["id"], "in_progress", reason)
    return ctx.result_of(done, "shift", "starts_at", "status")


@action(
    "approve_swap_depth_guard",
    "scheduling",
    "Approve a requested shift swap",
    ref("swap", "shift_swap"),
    text("reason"),
)
def approve_swap_depth_guard(ctx: ActionContext) -> dict[str, Any]:
    swap = ctx.record("shift_swap", ctx.param("swap"))
    reason = ctx.reason("approve_reason_short", "approve reason is too short")
    ctx.require_status(swap, ("requested",), "swap_not_requested", "only requested approves")
    done = ctx.move("shift_swap", swap["id"], "approved", reason)
    return ctx.result_of(done, "swap", "status", cover=done["cover"])


@action(
    "verify_absence_depth_guard",
    "scheduling",
    "Verify a reported absence",
    ref("absence", "absence"),
    text("reason"),
)
def verify_absence_depth_guard(ctx: ActionContext) -> dict[str, Any]:
    absence = ctx.record("absence", ctx.param("absence"))
    reason = ctx.reason("verify_reason_short", "verify reason is too short")
    ctx.require_status(absence, ("reported",), "absence_not_reported", "only reported verifies")
    done = ctx.move("absence", absence["id"], "verified", reason)
    return ctx.result_of(done, "absence", "kind", "absence_date", "status")


@action(
    "approve_leave_depth_guard",
    "scheduling",
    "Approve a requested leave",
    ref("leave", "leave_request"),
    text("reason"),
)
def approve_leave_depth_guard(ctx: ActionContext) -> dict[str, Any]:
    leave = ctx.record("leave_request", ctx.param("leave"))
    reason = ctx.reason("approve_reason_short", "approve reason is too short")
    ctx.require_status(leave, ("requested",), "leave_not_requested", "only requested approves")
    done = ctx.move("leave_request", leave["id"], "approved", reason)
    return ctx.result_of(done, "leave", "kind", "days", "status")
