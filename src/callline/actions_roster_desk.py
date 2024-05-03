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
    allowance = int(ctx.param("allowance_days"))
    ctx.require(1 <= allowance <= 366, "out_of_range", "allowance_days is out of range")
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


@action(
    ActionSpec(
        "complete_swap",
        "scheduling",
        "Complete a shift swap after rechecking cover availability",
        "complete_swap",
        (ref("swap", "shift_swap"),),
    )
)
def complete_swap(ctx: ActionContext) -> dict[str, Any]:
    swap = ctx.record("shift_swap", ctx.param("swap"))
    ctx.require(
        swap["status"] in ("requested", "approved"),
        "swap_not_open",
        "only an open shift swap can be completed",
    )
    shift = ctx.record("shift", swap["shift"])
    ctx.require(
        shift["agent"] == swap["requester"],
        "swap_stale",
        "shift no longer belongs to the requester",
    )
    ctx.require(
        shift["status"] == "scheduled",
        "swap_shift_not_scheduled",
        "swapped shift is not scheduled",
    )
    cover = ctx.record("agent", swap["cover"])
    _require_active_cover(ctx, cover, swap["requester"])
    _require_cover_free(ctx, cover["id"], shift["starts_at"], shift["ends_at"])
    ctx.update("shift", shift["id"], {"agent": cover["id"]})
    done = ctx.move_through("shift_swap", swap, "approved", "completed")
    requester = ctx.record("agent", swap["requester"])
    return {
        "swap": done["code"],
        "shift": shift["code"],
        "requester": requester["code"],
        "cover": cover["code"],
    }


@action(
    ActionSpec(
        "mark_roster_worked",
        "scheduling",
        "Mark a published roster day worked for a queue",
        "mark_roster_worked",
        (text("work_date"), ref("queue", "queue")),
    )
)
def mark_roster_worked(ctx: ActionContext) -> dict[str, Any]:
    queue = ctx.record("queue", ctx.param("queue"))
    work_date = str(ctx.param("work_date"))
    planned = ctx.tally(
        "SELECT COUNT(*) FROM roster_entry WHERE work_date = ? AND queue = ? "
        "AND status = 'planned'",
        (work_date, queue["id"]),
    )
    ctx.require(
        planned == 0,
        "roster_unpublished_entries",
        "roster day still has unpublished entries for the queue",
    )
    rows = ctx.store.conn.execute(
        "SELECT id, agent, pattern FROM roster_entry WHERE work_date = ? AND queue = ? "
        "AND status = 'published' ORDER BY id",
        (work_date, queue["id"]),
    ).fetchall()
    ctx.require(bool(rows), "roster_none_published", "no published roster entries that day")
    for row in rows:
        absent = ctx.tally(
            "SELECT COUNT(*) FROM absence WHERE agent = ? AND absence_date = ?",
            (row["agent"], work_date),
        )
        ctx.require(absent == 0, "roster_agent_absent", "a rostered agent is absent that day")
        pattern = ctx.record("shift_pattern", row["pattern"])
        ctx.require(
            pattern["status"] == "active",
            "roster_pattern_not_active",
            "a rostered shift pattern is not active",
        )
    worked = [ctx.move("roster_entry", row["id"], "worked")["code"] for row in rows]
    return {"work_date": work_date, "queue": queue["code"], "worked": worked, "count": len(worked)}


@action(
    ActionSpec(
        "reject_overtime_over_cap",
        "scheduling",
        "Reject overtime that would breach a monthly cap",
        "reject_overtime_over_cap",
        (
            ref("request", "overtime_request"),
            count("cap_hours", minimum=1, maximum=744),
            text("reason"),
        ),
    )
)
def reject_overtime_over_cap(ctx: ActionContext) -> dict[str, Any]:
    request = ctx.record("overtime_request", ctx.param("request"))
    ctx.require(
        request["status"] == "requested",
        "overtime_not_requested",
        "only a requested overtime request can be rejected over cap",
    )
    cap = int(ctx.param("cap_hours"))
    ctx.require(1 <= cap <= 744, "out_of_range", "cap_hours is out of range")
    month = str(request["work_date"])[:7]
    approved = ctx.tally(
        "SELECT COALESCE(SUM(hours), 0) FROM overtime_request WHERE agent = ? "
        "AND status IN ('approved', 'worked') AND substr(work_date, 1, 7) = ?",
        (request["agent"], month),
    )
    ctx.require(
        approved + int(request["hours"]) > cap,
        "overtime_within_cap",
        "overtime fits within the monthly cap",
    )
    rejected = ctx.move(
        "overtime_request", request["id"], "rejected", reason=str(ctx.param("reason"))
    )
    return {
        "request": rejected["code"],
        "hours": request["hours"],
        "approved_before": approved,
        "cap_hours": cap,
        "month": month,
    }
