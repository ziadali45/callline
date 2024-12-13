"""Workforce depth actions with cross-entity guards."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "approve_staffing_plan_depth_guard",
    "workforce",
    "Approve a draft staffing plan",
    ref("plan", "staffing_plan"),
    text("reason"),
)
def approve_staffing_plan_depth_guard(ctx: ActionContext) -> dict[str, Any]:
    plan = ctx.record("staffing_plan", ctx.param("plan"))
    reason = ctx.reason("approve_reason_short", "approve reason is too short")
    ctx.require_status(plan, ("draft",), "plan_not_draft", "only draft approves")
    done = ctx.move("staffing_plan", plan["id"], "approved", reason)
    return ctx.result_of(
        done,
        "plan",
        "plan_date",
        "status",
        required_agents=done["required_agents"],
        planned_agents=done["planned_agents"],
    )


@action(
    "excuse_adherence_guard",
    "workforce",
    "Excuse a recorded adherence event",
    ref("event", "adherence_event"),
    text("reason"),
)
def excuse_adherence_guard(ctx: ActionContext) -> dict[str, Any]:
    event = ctx.record("adherence_event", ctx.param("event"))
    reason = ctx.reason("excuse_reason_short", "excuse reason is too short")
    ctx.require_status(event, ("recorded",), "event_not_recorded", "only recorded excuses")
    done = ctx.move("adherence_event", event["id"], "excused", reason)
    return ctx.result_of(done, "event", "kind", "minutes", "status")


@action(
    "retire_aux_code_guard",
    "workforce",
    "Retire an active aux code",
    ref("code", "aux_code"),
    text("reason"),
)
def retire_aux_code_guard(ctx: ActionContext) -> dict[str, Any]:
    code = ctx.record("aux_code", ctx.param("code"))
    reason = ctx.reason("retire_reason_short", "retire reason is too short")
    ctx.require_status(code, ("active",), "aux_retired", "aux code already retired")
    open_breaks = ctx.tally(
        "SELECT COUNT(*) FROM break_entry WHERE aux_code = ? AND status = 'open'", (code["id"],)
    )
    ctx.require(open_breaks == 0, "aux_in_use", "aux code has open breaks")
    done = ctx.move("aux_code", code["id"], "retired", reason)
    return ctx.result_of(done, "code", "name", "category", "status")


@action(
    "close_break_entry_guard",
    "workforce",
    "Close an open break entry",
    ref("entry", "break_entry"),
    text("reason"),
)
def close_break_entry_guard(ctx: ActionContext) -> dict[str, Any]:
    entry = ctx.record("break_entry", ctx.param("entry"))
    reason = ctx.reason("close_reason_short", "close reason is too short")
    ctx.require_status(entry, ("open",), "break_not_open", "only open closes")
    done = ctx.move("break_entry", entry["id"], "closed", reason)
    return ctx.result_of(done, "entry", "minutes", "status")
