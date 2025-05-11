"""People insight actions with cross-entity guards.

Training start needs a site or team, return from leave needs upcoming
roster cover, skill expiry follows the certification date, and roster
cancellation stays ahead of the work date. Refusals write nothing.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import date_f, ref, text


@action(
    "start_training_guard",
    "people",
    "Move an applicant into training with a placement",
    ref("agent", "agent"),
    text("reason"),
)
def start_training_guard(ctx: ActionContext) -> dict[str, Any]:
    agent = ctx.record("agent", ctx.param("agent"))
    reason = ctx.reason("training_reason_short", "training reason is too short")
    ctx.require_status(
        agent, ("applicant",), "agent_not_applicant", "only an applicant enters training"
    )
    teams = ctx.tally(
        "SELECT COUNT(*) FROM team_member WHERE agent = ? AND status = 'active'",
        (agent["id"],),
    )
    ctx.require(
        agent["site"] is not None or teams > 0,
        "agent_without_placement",
        "agent has neither a site nor a team placement",
    )
    done = ctx.move("agent", agent["id"], "training", reason)
    return ctx.result_of(done, "agent", "name", "status", "employment", active_teams=teams)


@action(
    "return_from_leave_guard",
    "people",
    "Return an agent from leave with upcoming roster cover",
    ref("agent", "agent"),
    date_f("as_of"),
    text("reason"),
)
def return_from_leave_guard(ctx: ActionContext) -> dict[str, Any]:
    agent = ctx.record("agent", ctx.param("agent"))
    reason = ctx.reason("leave_reason_short", "return reason is too short")
    ctx.require_status(
        agent, ("on_leave",), "agent_not_on_leave", "only an agent on leave can return"
    )
    upcoming = ctx.tally(
        "SELECT COUNT(*) FROM roster_entry WHERE agent = ? "
        "AND status IN ('planned','published') AND work_date >= ?",
        (agent["id"], str(ctx.param("as_of"))),
    )
    ctx.require(upcoming > 0, "agent_without_roster", "agent has no upcoming roster entries")
    done = ctx.move("agent", agent["id"], "active", reason)
    return ctx.result_of(done, "agent", "name", "status", upcoming_roster=upcoming)


@action(
    "expire_agent_skill_guard",
    "people",
    "Expire an agent skill on or after its expiry date",
    ref("agent_skill", "agent_skill"),
    date_f("as_of"),
    text("reason"),
)
def expire_agent_skill_guard(ctx: ActionContext) -> dict[str, Any]:
    held = ctx.record("agent_skill", ctx.param("agent_skill"))
    reason = ctx.reason("skill_reason_short", "expiry reason is too short")
    ctx.require_status(
        held, ("active",), "skill_not_active", "only an active skill holding expires"
    )
    ctx.require(
        held["expires_on"] is not None,
        "skill_without_expiry",
        "skill holding has no expiry date",
    )
    days_past = ctx.age_days(ctx.param("as_of"), held["expires_on"])
    ctx.require(days_past >= 0, "skill_not_yet_expired", "skill expiry has not been reached")
    agent = ctx.record("agent", held["agent"])
    skill = ctx.record("skill", held["skill"])
    done = ctx.move("agent_skill", held["id"], "expired", reason)
    return ctx.result_of(
        done,
        "agent_skill",
        "level",
        "status",
        agent=agent["code"],
        skill=skill["code"],
        days_past_expiry=days_past,
    )


@action(
    "cancel_roster_entry_guard",
    "people",
    "Cancel a future roster entry",
    ref("entry", "roster_entry"),
    date_f("as_of"),
    text("reason"),
)
def cancel_roster_entry_guard(ctx: ActionContext) -> dict[str, Any]:
    entry = ctx.record("roster_entry", ctx.param("entry"))
    reason = ctx.reason("roster_reason_short", "cancellation reason is too short")
    ctx.require_status(
        entry,
        ("planned", "published"),
        "roster_not_cancellable",
        "only a planned or published entry can be cancelled",
    )
    days_ahead = ctx.age_days(entry["work_date"], ctx.param("as_of"))
    ctx.require(days_ahead >= 0, "roster_in_past", "roster entry is in the past")
    agent = ctx.record("agent", entry["agent"])
    done = ctx.move("roster_entry", entry["id"], "cancelled", reason)
    return ctx.result_of(
        done,
        "entry",
        "work_date",
        "status",
        agent=agent["code"],
        days_ahead=days_ahead,
    )
