"""Workforce review actions: plan execution and forecast supersession.

Execution requires planned agents to cover the requirement after
shrinkage; supersession requires a newer published forecast.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "execute_plan_review_guard",
    "workforce",
    "Execute an approved staffing plan covering its requirement",
    ref("staffing_plan", "staffing_plan"),
    text("reason"),
)
def execute_plan_review_guard(ctx: ActionContext) -> dict[str, Any]:
    plan = ctx.record("staffing_plan", ctx.param("staffing_plan"))
    reason = ctx.reason("plan_execute_reason_short")
    ctx.require_status(
        plan, ("approved",), "plan_not_approved", "only an approved plan can execute"
    )
    effective = int(plan["planned_agents"]) * (100 - int(plan["shrinkage_pct"])) // 100
    ctx.require(
        effective >= int(plan["required_agents"]),
        "plan_under_covered",
        "planned agents do not cover the requirement after shrinkage",
    )
    done = ctx.move("staffing_plan", plan["id"], "executed", reason)
    return ctx.result_of(done, "staffing_plan", "status", effective_agents=effective)


@action(
    "supersede_forecast_review_guard",
    "workforce",
    "Supersede a published forecast replaced by a newer publication",
    ref("forecast", "forecast"),
    text("reason"),
)
def supersede_forecast_review_guard(ctx: ActionContext) -> dict[str, Any]:
    forecast = ctx.record("forecast", ctx.param("forecast"))
    reason = ctx.reason("forecast_supersede_reason_short")
    ctx.require_status(
        forecast,
        ("published",),
        "forecast_not_published",
        "only a published forecast can be superseded",
    )
    replacements = ctx.tally(
        "SELECT COUNT(*) FROM forecast WHERE queue = ? AND forecast_date = ? "
        "AND id > ? AND status = 'published'",
        (
            forecast["queue"],
            forecast["forecast_date"],
            forecast["id"],
        ),
    )
    ctx.require(
        replacements > 0,
        "forecast_no_replacement",
        "no newer published forecast covers this date",
    )
    done = ctx.move("forecast", forecast["id"], "superseded", reason)
    return ctx.result_of(done, "forecast", "status", replacements=replacements)
