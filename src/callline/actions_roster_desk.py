"""Roster desk actions with cross-entity guards.

Each handler rechecks the records around the one it moves -- cover
availability, leave already taken, roster state -- and refuses with a
stable code before writing anything, so a refusal leaves every record
exactly as it was.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ActionSpec, count, ref, text


def _require_cover_free(ctx: ActionContext, cover_id: int, starts_at: str, ends_at: str) -> None:
    """Refuse when the cover already works, is on leave, or is absent."""
    overlapping = ctx.tally(
        "SELECT COUNT(*) FROM shift WHERE agent = ? "
        "AND status NOT IN ('cancelled', 'missed') AND starts_at < ? AND ends_at > ?",
        (cover_id, ends_at, starts_at),
    )
    ctx.require(
        overlapping == 0, "cover_overlapping_shift", "cover already has an overlapping shift"
    )
    on_leave = ctx.tally(
        "SELECT COUNT(*) FROM leave_request WHERE agent = ? "
        "AND status IN ('approved', 'taken') AND starts_on <= date(?) AND ends_on >= date(?)",
        (cover_id, starts_at, starts_at),
    )
    ctx.require(on_leave == 0, "cover_on_leave", "cover has approved leave over the shift")
    absent = ctx.tally(
        "SELECT COUNT(*) FROM absence WHERE agent = ? AND absence_date = date(?)",
        (cover_id, starts_at),
    )
    ctx.require(absent == 0, "cover_absent", "cover is recorded absent on the shift date")


def _require_active_cover(ctx: ActionContext, cover: dict[str, Any], owner_id: int) -> None:
    ctx.require(cover["id"] != owner_id, "cover_is_owner", "cover must be a different agent")
    ctx.require(cover["status"] == "active", "cover_not_active", "cover agent is not active")


@action(
    ActionSpec(
        "cancel_shift_with_cover",
        "scheduling",
        "Cancel a shift and rebook it for a cover agent",
        "cancel_shift_with_cover",
        (ref("shift", "shift"), ref("cover", "agent"), text("reason")),
    )
)
def cancel_shift_with_cover(ctx: ActionContext) -> dict[str, Any]:
    shift = ctx.record("shift", ctx.param("shift"))
    ctx.require(
        shift["status"] == "scheduled",
        "shift_not_cancellable",
        "only a scheduled shift can be cancelled with cover",
    )
    cover = ctx.record("agent", ctx.param("cover"))
    _require_active_cover(ctx, cover, shift["agent"])
    _require_cover_free(ctx, cover["id"], shift["starts_at"], shift["ends_at"])
    replacement = ctx.create(
        "shift",
        {
            "agent": cover["id"],
            "queue": shift["queue"],
            "starts_at": shift["starts_at"],
            "ends_at": shift["ends_at"],
            "planned_break_minutes": shift["planned_break_minutes"],
        },
    )
    cancelled = ctx.move("shift", shift["id"], "cancelled", reason=str(ctx.param("reason")))
    queue = ctx.record("queue", shift["queue"])
    return {
        "shift": cancelled["code"],
        "replacement": replacement["code"],
        "cover": cover["code"],
        "queue": queue["code"],
    }


@action(
    ActionSpec(
        "approve_leave_with_balance",
        "scheduling",
        "Approve leave after rechecking overlap and allowance",
        "approve_leave_with_balance",
        (ref("leave", "leave_request"), count("allowance_days", minimum=1, maximum=366)),
    )
)
def approve_leave_with_balance(ctx: ActionContext) -> dict[str, Any]:
    leave = ctx.record("leave_request", ctx.param("leave"))
    ctx.require(
        leave["status"] == "requested",
        "leave_not_requested",
        "only a requested leave request can be approved",
    )
    overlapping = ctx.tally(
        "SELECT COUNT(*) FROM leave_request WHERE agent = ? AND id != ? "
        "AND status IN ('approved', 'taken') AND starts_on <= ? AND ends_on >= ?",
        (leave["agent"], leave["id"], leave["ends_on"], leave["starts_on"]),
    )
    ctx.require(overlapping == 0, "leave_overlap", "agent already has approved leave then")
    used = ctx.tally(
        "SELECT COALESCE(SUM(days), 0) FROM leave_request WHERE agent = ? AND kind = ? "
        "AND status IN ('approved', 'taken')",
        (leave["agent"], leave["kind"]),
    )
    allowance = int(ctx.param("allowance_days"))
    ctx.require(
        used + int(leave["days"]) <= allowance,
        "leave_allowance_exceeded",
        "leave would exceed the allowance for its kind",
    )
    scheduled = ctx.tally(
        "SELECT COUNT(*) FROM shift WHERE agent = ? "
        "AND status IN ('scheduled', 'in_progress') "
        "AND date(starts_at) BETWEEN ? AND ?",
        (leave["agent"], leave["starts_on"], leave["ends_on"]),
    )
    approved = ctx.move("leave_request", leave["id"], "approved")
    return {
        "leave": approved["code"],
        "kind": leave["kind"],
        "days": leave["days"],
        "used_before": used,
        "remaining_after": allowance - used - int(leave["days"]),
        "scheduled_shifts": scheduled,
    }
