"""Scheduling-desk actions: fairness, verification, and load guards.

Each handler rechecks the records around the one it moves -- cover
fairness and availability, absence evidence, overtime load, leave
liability, holiday cover -- and refuses with a stable code before
writing anything, so a refusal leaves every record as it was.
"""

from __future__ import annotations

from datetime import date
from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import count, ref, text


def _reason(ctx: ActionContext, code: str) -> str:
    reason = str(ctx.param("reason")).strip()
    ctx.require(len(reason) >= 8, code, "a reason of at least eight characters is required")
    return reason


@action(
    "approve_swap_with_fairness",
    "scheduling",
    "Approve a swap while the cover's net giving stays under a cap",
    ref("swap", "shift_swap"),
    count("max_net_covers", minimum=0, maximum=99),
    text("reason"),
)
def approve_swap_with_fairness(ctx: ActionContext) -> dict[str, Any]:
    swap = ctx.record("shift_swap", ctx.param("swap"))
    reason = _reason(ctx, "swap_reason_short")
    ctx.require_status(swap, ("requested",), "swap_not_requested", "only a requested swap approves")
    cap = int(ctx.param("max_net_covers"))
    ctx.require(0 <= cap <= 99, "out_of_range", "max_net_covers is out of range")
    shift = ctx.require_swap_current(swap)
    ctx.require_status(shift, ("scheduled",), "swap_shift_not_scheduled", "shift is not scheduled")
    cover = ctx.record("agent", swap["cover"])
    ctx.require_status(cover, ("active",), "cover_not_active", "cover agent is not active")
    ctx.require_zero(
        "SELECT COUNT(*) FROM shift WHERE agent = ? AND status NOT IN ('cancelled','missed') "
        "AND starts_at < ? AND ends_at > ?",
        (cover["id"], shift["ends_at"], shift["starts_at"]),
        "cover_overlapping_shift",
        "cover already has an overlapping shift",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM leave_request WHERE agent = ? AND status IN ('approved','taken') "
        "AND starts_on <= date(?) AND ends_on >= date(?)",
        (cover["id"], shift["starts_at"], shift["starts_at"]),
        "cover_on_leave",
        "cover has approved leave over the shift",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM absence WHERE agent = ? AND absence_date = date(?)",
        (cover["id"], shift["starts_at"]),
        "cover_absent",
        "cover is recorded absent on the shift date",
    )
    given = ctx.tally(
        "SELECT COUNT(*) FROM shift_swap WHERE cover = ? AND status = 'completed'", (cover["id"],)
    )
    taken = ctx.tally(
        "SELECT COUNT(*) FROM shift_swap WHERE requester = ? AND status = 'completed'",
        (cover["id"],),
    )
    ctx.require(given - taken < cap, "swap_cover_overloaded", "cover gives more than the cap")
    done = ctx.move("shift_swap", swap["id"], "approved", reason)
    requester = ctx.record("agent", swap["requester"])
    return {
        "swap": done["code"], "shift": shift["code"],
        "requester": requester["code"], "cover": cover["code"],
        "status": done["status"], "cover_net_before": given - taken,
        "max_net_covers": cap,
    }


@action(
    "verify_absence_guard",
    "scheduling",
    "Verify a reported absence once its evidence clears",
    ref("absence", "absence"),
    text("as_of"),
    text("reason"),
)
def verify_absence_guard(ctx: ActionContext) -> dict[str, Any]:
    absence = ctx.record("absence", ctx.param("absence"))
    reason = _reason(ctx, "absence_reason_short")
    ctx.require_status(absence, ("reported",), "absence_not_reported", "absence not reported")
    ctx.require(
        str(absence["absence_date"]) <= str(ctx.param("as_of")),
        "absence_in_future",
        "absence date has not arrived yet",
    )
    ctx.require(bool(absence["notified_at"]), "absence_unnotified", "absence was never notified")
    ctx.require_zero(
        "SELECT COUNT(*) FROM absence WHERE agent = ? AND absence_date = ? AND id != ?",
        (absence["agent"], absence["absence_date"], absence["id"]),
        "absence_duplicate",
        "another absence already covers that agent and date",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM leave_request WHERE agent = ? AND status IN ('approved','taken') "
        "AND starts_on <= ? AND ends_on >= ?",
        (absence["agent"], absence["absence_date"], absence["absence_date"]),
        "absence_on_leave",
        "agent was on approved leave that date",
    )
    done = ctx.move("absence", absence["id"], "verified", reason)
    agent = ctx.record("agent", absence["agent"])
    lag = (
        date.fromisoformat(str(absence["notified_at"])[:10])
        - date.fromisoformat(str(absence["absence_date"]))
    ).days
    return {
        "absence": done["code"], "agent": agent["code"],
        "kind": done["kind"], "status": done["status"],
        "notice_lag_days": lag,
    }


@action(
    "approve_overtime_within_load",
    "scheduling",
    "Approve overtime inside the monthly load cap",
    ref("request", "overtime_request"),
    text("as_of"),
    count("cap_hours", minimum=1, maximum=744),
    text("reason"),
)
def approve_overtime_within_load(ctx: ActionContext) -> dict[str, Any]:
    request = ctx.record("overtime_request", ctx.param("request"))
    reason = _reason(ctx, "overtime_reason_short")
    ctx.require_status(
        request, ("requested",), "overtime_not_requested", "only requested overtime approves"
    )
    cap = int(ctx.param("cap_hours"))
    ctx.require(1 <= cap <= 744, "out_of_range", "cap_hours is out of range")
    ctx.require(
        str(request["work_date"]) >= str(ctx.param("as_of")),
        "overtime_in_past",
        "overtime work date has already passed",
    )
    ctx.require(
        int(request["rate_multiplier_pct"]) <= 75,
        "overtime_rate_excessive",
        "overtime rate premium is above the desk ceiling",
    )
    agent = ctx.record("agent", request["agent"])
    ctx.require_status(agent, ("active",), "overtime_agent_not_active", "agent is not active")
    ctx.require_zero(
        "SELECT COUNT(*) FROM absence WHERE agent = ? AND absence_date = ?",
        (agent["id"], request["work_date"]),
        "overtime_agent_absent",
        "agent is recorded absent on the work date",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM leave_request WHERE agent = ? AND status IN ('approved','taken') "
        "AND starts_on <= ? AND ends_on >= ?",
        (agent["id"], request["work_date"], request["work_date"]),
        "overtime_on_leave",
        "agent has approved leave over the work date",
    )
    month = str(request["work_date"])[:7]
    approved = ctx.tally(
        "SELECT COALESCE(SUM(hours), 0) FROM overtime_request WHERE agent = ? "
        "AND status IN ('approved','worked') AND substr(work_date, 1, 7) = ?",
        (agent["id"], month),
    )
    ctx.require(
        approved + int(request["hours"]) <= cap,
        "overtime_cap_exceeded",
        "overtime would breach the monthly load cap",
    )
    done = ctx.move("overtime_request", request["id"], "approved", reason)
    return {
        "request": done["code"], "agent": agent["code"],
        "hours": request["hours"], "month": month,
        "approved_before": approved, "remaining_after": cap - approved - int(request["hours"]),
        "status": done["status"],
    }


@action(
    "reject_leave_over_liability",
    "scheduling",
    "Reject leave that would breach its kind allowance",
    ref("leave", "leave_request"),
    count("allowance_days", minimum=1, maximum=366),
    text("reason"),
)
def reject_leave_over_liability(ctx: ActionContext) -> dict[str, Any]:
    leave = ctx.record("leave_request", ctx.param("leave"))
    reason = _reason(ctx, "leave_reason_short")
    ctx.require_status(leave, ("requested",), "leave_not_requested", "only requested leave rejects")
    allowance = int(ctx.param("allowance_days"))
    ctx.require(1 <= allowance <= 366, "out_of_range", "allowance_days is out of range")
    used = ctx.tally(
        "SELECT COALESCE(SUM(days), 0) FROM leave_request WHERE agent = ? AND kind = ? "
        "AND status IN ('approved','taken')",
        (leave["agent"], leave["kind"]),
    )
    ctx.require(
        used + int(leave["days"]) > allowance,
        "leave_within_allowance",
        "leave fits within the allowance for its kind",
    )
    done = ctx.move("leave_request", leave["id"], "rejected", reason)
    return {
        "leave": done["code"], "kind": leave["kind"],
        "days": leave["days"], "used_before": used,
        "allowance_days": allowance, "excess_days": used + int(leave["days"]) - allowance,
        "status": done["status"],
    }


@action(
    "observe_holiday_guard",
    "scheduling",
    "Observe a holiday once its cover clears the floor",
    ref("holiday", "holiday"),
    text("as_of"),
    count("min_agents", minimum=0, maximum=999),
    text("reason"),
)
def observe_holiday_guard(ctx: ActionContext) -> dict[str, Any]:
    holiday = ctx.record("holiday", ctx.param("holiday"))
    reason = _reason(ctx, "holiday_reason_short")
    ctx.require_status(
        holiday, ("declared",), "holiday_not_declared", "only a declared holiday observes"
    )
    ctx.require(
        str(holiday["holiday_date"]) <= str(ctx.param("as_of")),
        "holiday_not_due",
        "holiday date has not arrived yet",
    )
    floor = int(ctx.param("min_agents"))
    ctx.require(0 <= floor <= 999, "out_of_range", "min_agents is out of range")
    shifts = ctx.tally(
        "SELECT COUNT(*) FROM shift WHERE date(starts_at) = ? "
        "AND status IN ('scheduled','in_progress','completed')",
        (holiday["holiday_date"],),
    )
    agents = ctx.tally(
        "SELECT COUNT(DISTINCT agent) FROM shift WHERE date(starts_at) = ? "
        "AND status IN ('scheduled','in_progress','completed')",
        (holiday["holiday_date"],),
    )
    ctx.require(agents >= floor, "holiday_understaffed", "holiday cover is below the agent floor")
    on_leave = ctx.tally(
        "SELECT COUNT(DISTINCT agent) FROM leave_request WHERE status IN ('approved','taken') "
        "AND starts_on <= ? AND ends_on >= ?",
        (holiday["holiday_date"], holiday["holiday_date"]),
    )
    ctx.require(
        on_leave <= agents,
        "holiday_leave_collision",
        "more agents are on leave than are covering the holiday",
    )
    done = ctx.move("holiday", holiday["id"], "observed", reason)
    return {
        "holiday": done["code"], "name": holiday["name"],
        "holiday_date": holiday["holiday_date"], "status": done["status"],
        "shifts": shifts, "shift_agents": agents,
        "agents_on_leave": on_leave,
    }
