"""People depth actions with cross-entity guards."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "start_agent_training_guard",
    "people",
    "Start training for an applicant",
    ref("agent", "agent"),
    text("reason"),
)
def start_agent_training_guard(ctx: ActionContext) -> dict[str, Any]:
    agent = ctx.record("agent", ctx.param("agent"))
    reason = ctx.reason("training_reason_short", "training reason is too short")
    ctx.require_status(agent, ("applicant",), "agent_not_applicant", "only applicants train")
    done = ctx.move("agent", agent["id"], "training", reason)
    return ctx.result_of(done, "agent", "name", "status")


@action(
    "activate_team_guard",
    "people",
    "Activate a forming team with members",
    ref("team", "team"),
    text("reason"),
)
def activate_team_guard(ctx: ActionContext) -> dict[str, Any]:
    team = ctx.record("team", ctx.param("team"))
    reason = ctx.reason("activate_reason_short", "activate reason is too short")
    ctx.require_status(team, ("forming",), "team_not_forming", "only forming activates")
    members = ctx.tally(
        "SELECT COUNT(*) FROM team_member WHERE team = ? AND status = 'active'", (team["id"],)
    )
    ctx.require(members > 0, "team_empty", "team has no active members")
    done = ctx.move("team", team["id"], "active", reason)
    return ctx.result_of(done, "team", "name", "status", active_members=members)


@action(
    "activate_shift_pattern_guard",
    "people",
    "Activate a draft shift pattern",
    ref("pattern", "shift_pattern"),
    text("reason"),
)
def activate_shift_pattern_guard(ctx: ActionContext) -> dict[str, Any]:
    pattern = ctx.record("shift_pattern", ctx.param("pattern"))
    reason = ctx.reason("activate_reason_short", "activate reason is too short")
    ctx.require_status(pattern, ("draft",), "pattern_not_draft", "only draft activates")
    done = ctx.move("shift_pattern", pattern["id"], "active", reason)
    return ctx.result_of(done, "pattern", "name", "status", break_minutes=done["break_minutes"])


@action(
    "publish_roster_entry_guard",
    "people",
    "Publish a planned roster entry",
    ref("entry", "roster_entry"),
    text("reason"),
)
def publish_roster_entry_guard(ctx: ActionContext) -> dict[str, Any]:
    entry = ctx.record("roster_entry", ctx.param("entry"))
    reason = ctx.reason("publish_reason_short", "publish reason is too short")
    ctx.require_status(entry, ("planned",), "entry_not_planned", "only planned publishes")
    done = ctx.move("roster_entry", entry["id"], "published", reason)
    return ctx.result_of(done, "entry", "work_date", "status")
