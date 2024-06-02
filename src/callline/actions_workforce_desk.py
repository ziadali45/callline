"""Workforce desk actions with cross-entity guards.

Each handler rechecks the records around the one it moves -- effective
staffing after shrinkage, aux limits, earlier published forecasts --
and refuses with a stable code before writing anything, so a refusal
leaves every record exactly as it was.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ActionSpec, count, ref, stamp_f, text


@action(
    ActionSpec(
        "approve_staffing_plan_gap_guard",
        "workforce",
        "Approve a staffing plan within a planned-gap tolerance",
        "approve_staffing_plan_gap_guard",
        (ref("plan", "staffing_plan"), count("max_gap", minimum=0, maximum=1000)),
    )
)
def approve_staffing_plan_gap_guard(ctx: ActionContext) -> dict[str, Any]:
    plan = ctx.record("staffing_plan", ctx.param("plan"))
    ctx.require_status(
        plan, ("draft",), "plan_not_draft", "only a draft staffing plan can be approved"
    )
    max_gap = int(ctx.param("max_gap"))
    ctx.require(0 <= max_gap <= 1000, "out_of_range", "max_gap is out of range")
    required = int(plan["required_agents"])
    planned = int(plan["planned_agents"])
    effective = planned * (100 - int(plan["shrinkage_pct"])) // 100
    ctx.require(
        effective >= required,
        "staffing_gap",
        "planned headcount after shrinkage does not cover required agents",
    )
    gap = planned - required
    ctx.require(
        gap <= max_gap, "staffing_gap_too_wide", "planned gap exceeds the approved tolerance"
    )
    published = ctx.tally(
        "SELECT COUNT(*) FROM forecast WHERE queue = ? AND forecast_date = ? "
        "AND status = 'published'",
        (plan["queue"], plan["plan_date"]),
    )
    ctx.require(
        published > 0,
        "forecast_not_published",
        "no published forecast covers that queue day",
    )
    approved = ctx.move("staffing_plan", plan["id"], "approved")
    queue = ctx.record("queue", plan["queue"])
    return {
        "plan": approved["code"],
        "queue": queue["code"],
        "plan_date": plan["plan_date"],
        "required": required,
        "planned": planned,
        "effective": effective,
        "gap": gap,
    }


@action(
    ActionSpec(
        "excuse_adherence_event",
        "workforce",
        "Excuse a recorded adherence event within a minute cap",
        "excuse_adherence_event",
        (
            ref("event", "adherence_event"),
            count("max_minutes", minimum=0, maximum=1440),
            text("reason"),
        ),
    )
)
def excuse_adherence_event(ctx: ActionContext) -> dict[str, Any]:
    event = ctx.record("adherence_event", ctx.param("event"))
    ctx.require_status(
        event,
        ("recorded",),
        "adherence_not_recorded",
        "only a recorded adherence event can be excused",
    )
    max_minutes = int(ctx.param("max_minutes"))
    ctx.require(0 <= max_minutes <= 1440, "out_of_range", "max_minutes is out of range")
    minutes = int(event["minutes"])
    ctx.require(
        minutes <= max_minutes,
        "adherence_over_excuse_cap",
        "adherence minutes exceed the excuse cap",
    )
    agent = ctx.record("agent", event["agent"])
    ctx.require(
        agent["status"] in ("active", "on_leave"),
        "agent_not_active",
        "adherence agent is not active",
    )
    excused = ctx.move("adherence_event", event["id"], "excused", reason=str(ctx.param("reason")))
    return {
        "event": excused["code"],
        "agent": agent["code"],
        "kind": event["kind"],
        "minutes": minutes,
        "max_minutes": max_minutes,
    }


@action(
    ActionSpec(
        "flag_break_overrun",
        "workforce",
        "Flag a closed break that reached eighty percent of its aux limit",
        "flag_break_overrun",
        (ref("entry", "break_entry"), text("reason")),
    )
)
def flag_break_overrun(ctx: ActionContext) -> dict[str, Any]:
    entry = ctx.record("break_entry", ctx.param("entry"))
    ctx.require_status(
        entry, ("closed",), "break_not_closed", "only a closed break can be flagged"
    )
    aux = ctx.record("aux_code", entry["aux_code"])
    minutes = int(entry["minutes"])
    limit = int(aux["max_minutes"])
    ctx.require(
        limit > 0 and minutes * 100 >= limit * 80,
        "break_within_limit",
        "break stayed below eighty percent of its aux limit",
    )
    flagged = ctx.move("break_entry", entry["id"], "flagged", reason=str(ctx.param("reason")))
    agent = ctx.record("agent", entry["agent"])
    return {
        "entry": flagged["code"],
        "agent": agent["code"],
        "aux_code": aux["code"],
        "minutes": minutes,
        "max_minutes": limit,
        "utilisation_bp": (minutes * 10000) // limit,
    }


@action(
    ActionSpec(
        "publish_forecast_supersede",
        "workforce",
        "Publish a forecast and supersede earlier published intervals",
        "publish_forecast_supersede",
        (ref("forecast", "forecast"),),
    )
)
def publish_forecast_supersede(ctx: ActionContext) -> dict[str, Any]:
    forecast = ctx.record("forecast", ctx.param("forecast"))
    ctx.require_status(
        forecast, ("draft",), "forecast_not_draft", "only a draft forecast can be published"
    )
    ctx.require(
        int(forecast["expected_contacts"]) > 0,
        "forecast_empty",
        "forecast expects no contacts",
    )
    rows = ctx.store.conn.execute(
        "SELECT id, code FROM forecast WHERE queue = ? AND interval_start = ? "
        "AND forecast_date < ? AND status = 'published' ORDER BY forecast_date, id",
        (forecast["queue"], forecast["interval_start"], forecast["forecast_date"]),
    ).fetchall()
    published = ctx.move("forecast", forecast["id"], "published")
    superseded = [ctx.move("forecast", row["id"], "superseded")["code"] for row in rows]
    queue = ctx.record("queue", forecast["queue"])
    return {
        "forecast": published["code"],
        "queue": queue["code"],
        "forecast_date": forecast["forecast_date"],
        "interval_start": forecast["interval_start"],
        "expected_contacts": forecast["expected_contacts"],
        "superseded": superseded,
    }


@action(
    ActionSpec(
        "close_break_entry",
        "workforce",
        "Close an open break within its aux limit",
        "close_break_entry",
        (ref("entry", "break_entry"), stamp_f("ended_at"), count("minutes", maximum=1440)),
    )
)
def close_break_entry(ctx: ActionContext) -> dict[str, Any]:
    entry = ctx.record("break_entry", ctx.param("entry"))
    ctx.require_status(entry, ("open",), "break_not_open", "only an open break can be closed")
    minutes = int(ctx.param("minutes"))
    ctx.require(0 <= minutes <= 1440, "out_of_range", "minutes is out of range")
    ended_at = str(ctx.param("ended_at"))
    ctx.require(
        ended_at > str(entry["started_at"]),
        "break_ends_before_start",
        "break must end after it starts",
    )
    aux = ctx.record("aux_code", entry["aux_code"])
    limit = int(aux["max_minutes"])
    ctx.require(
        minutes <= limit, "break_limit", "break exceeds the aux limit for its code"
    )
    ctx.update("break_entry", entry["id"], {"ended_at": ended_at, "minutes": minutes})
    closed = ctx.move("break_entry", entry["id"], "closed")
    agent = ctx.record("agent", entry["agent"])
    return {
        "entry": closed["code"],
        "agent": agent["code"],
        "aux_code": aux["code"],
        "minutes": minutes,
        "max_minutes": limit,
        "ended_at": ended_at,
    }
