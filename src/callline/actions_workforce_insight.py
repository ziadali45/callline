"""Workforce insight actions with cross-entity guards.

Forecast supersession keeps a published successor, staffing execution
waits for the plan date, adherence confirmation checks minutes, and
snapshot review checks the captured arithmetic. Refusals write
nothing and carry stable codes.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import date_f, ref, text


@action(
    "supersede_forecast_guard",
    "workforce",
    "Supersede a published forecast with a successor",
    ref("forecast", "forecast"),
    text("reason"),
)
def supersede_forecast_guard(ctx: ActionContext) -> dict[str, Any]:
    forecast = ctx.record("forecast", ctx.param("forecast"))
    reason = ctx.reason("forecast_reason_short", "supersession reason is too short")
    ctx.require_status(
        forecast, ("published",), "forecast_not_published", "only a published forecast supersedes"
    )
    successors = ctx.tally(
        "SELECT COUNT(*) FROM forecast WHERE queue = ? AND forecast_date > ? "
        "AND interval_start = ? AND id != ? AND status = 'published'",
        (
            forecast["queue"],
            forecast["forecast_date"],
            forecast["interval_start"],
            forecast["id"],
        ),
    )
    ctx.require(
        successors > 0, "forecast_without_successor", "no successor published forecast exists"
    )
    queue = ctx.record("queue", forecast["queue"])
    done = ctx.move("forecast", forecast["id"], "superseded", reason)
    return ctx.result_of(
        done,
        "forecast",
        "forecast_date",
        "interval_start",
        "status",
        queue=queue["code"],
        successors=successors,
    )


@action(
    "execute_staffing_plan_guard",
    "workforce",
    "Execute an approved staffing plan on its plan date",
    ref("plan", "staffing_plan"),
    date_f("as_of"),
    text("reason"),
)
def execute_staffing_plan_guard(ctx: ActionContext) -> dict[str, Any]:
    plan = ctx.record("staffing_plan", ctx.param("plan"))
    reason = ctx.reason("plan_reason_short", "execution reason is too short")
    ctx.require_status(plan, ("approved",), "plan_not_approved", "only an approved plan executes")
    ctx.require(
        str(ctx.param("as_of")) >= str(plan["plan_date"]),
        "plan_not_due",
        "staffing plan date has not been reached",
    )
    effective = int(plan["planned_agents"]) * (100 - int(plan["shrinkage_pct"])) // 100
    ctx.require(
        effective >= int(plan["required_agents"]),
        "plan_below_requirement",
        "effective staffing is below requirement after shrinkage",
    )
    queue = ctx.record("queue", plan["queue"])
    done = ctx.move("staffing_plan", plan["id"], "executed", reason)
    return ctx.result_of(
        done,
        "plan",
        "plan_date",
        "status",
        queue=queue["code"],
        effective_agents=effective,
        required_agents=done["required_agents"],
    )


@action(
    "confirm_adherence_event_guard",
    "workforce",
    "Confirm a recorded adherence event",
    ref("event", "adherence_event"),
    text("reason"),
)
def confirm_adherence_event_guard(ctx: ActionContext) -> dict[str, Any]:
    event = ctx.record("adherence_event", ctx.param("event"))
    reason = ctx.reason("adherence_reason_short", "confirmation reason is too short")
    ctx.require_status(
        event, ("recorded", "excused"), "event_not_confirmable", "event cannot be confirmed"
    )
    ctx.require(int(event["minutes"]) > 0, "event_minutes_zero", "adherence event has no minutes")
    agent = ctx.record("agent", event["agent"])
    done = ctx.move_through("adherence_event", event, "excused", "confirmed", reason)
    return ctx.result_of(done, "event", "kind", "minutes", "status", agent=agent["code"])


@action(
    "review_service_snapshot_guard",
    "workforce",
    "Review a captured service snapshot",
    ref("snapshot", "service_snapshot"),
    text("reason"),
)
def review_service_snapshot_guard(ctx: ActionContext) -> dict[str, Any]:
    snapshot = ctx.record("service_snapshot", ctx.param("snapshot"))
    reason = ctx.reason("snapshot_reason_short", "review reason is too short")
    ctx.require_status(
        snapshot, ("captured",), "snapshot_not_captured", "only a captured snapshot reviews"
    )
    offered = int(snapshot["offered"])
    answered = int(snapshot["answered"])
    abandoned = int(snapshot["abandoned"])
    ctx.require(
        answered + abandoned <= offered,
        "snapshot_counts_exceed_offered",
        "answered plus abandoned exceeds offered",
    )
    queue = ctx.record("queue", snapshot["queue"])
    done = ctx.move("service_snapshot", snapshot["id"], "reviewed", reason)
    return ctx.result_of(
        done,
        "snapshot",
        "status",
        queue=queue["code"],
        offered=offered,
        answer_bp=answered * 10000 // max(offered, 1),
        abandon_bp=abandoned * 10000 // max(offered, 1),
    )
