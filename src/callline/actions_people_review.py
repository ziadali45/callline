"""People review actions: clean agent exit and team disbanding.

Exit refuses while roster entries are upcoming or a team membership
is active; disbanding requires every membership to have ended.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import date_f, ref, text


@action(
    "exit_agent_review_guard",
    "people",
    "Exit an agent with no upcoming roster or active team membership",
    ref("agent", "agent"),
    date_f("as_of"),
    text("reason"),
)
def exit_agent_review_guard(ctx: ActionContext) -> dict[str, Any]:
    agent = ctx.record("agent", ctx.param("agent"))
    reason = ctx.reason("agent_exit_reason_short")
    ctx.require_status(
        agent,
        ("active", "on_leave"),
        "agent_not_employed",
        "only an active or on-leave agent can exit",
    )
    upcoming = ctx.tally(
        "SELECT COUNT(*) FROM roster_entry WHERE agent = ? AND work_date >= ? "
        "AND status IN ('planned','published')",
        (agent["id"], str(ctx.param("as_of"))),
    )
    ctx.require(upcoming == 0, "agent_roster_upcoming", "agent still has upcoming roster")
    memberships = ctx.tally(
        "SELECT COUNT(*) FROM team_member WHERE agent = ? AND status = 'active'",
        (agent["id"],),
    )
    ctx.require(memberships == 0, "agent_team_active", "agent still has an active team membership")
    done = ctx.move_through("agent", agent, "on_leave", "exited", reason)
    return ctx.result_of(done, "agent", "status", upcoming_roster=upcoming)


@action(
    "disband_team_review_guard",
    "people",
    "Disband an active team whose memberships have all ended",
    ref("team", "team"),
    text("reason"),
)
def disband_team_review_guard(ctx: ActionContext) -> dict[str, Any]:
    team = ctx.record("team", ctx.param("team"))
    reason = ctx.reason("team_disband_reason_short")
    ctx.require_status(team, ("active",), "team_not_active", "only an active team can disband")
    members = ctx.tally(
        "SELECT COUNT(*) FROM team_member WHERE team = ? AND status = 'active'",
        (team["id"],),
    )
    ctx.require(members == 0, "team_members_active", "team still has active members")
    departed = ctx.tally(
        "SELECT COUNT(*) FROM team_member WHERE team = ? AND status = 'left'",
        (team["id"],),
    )
    done = ctx.move("team", team["id"], "disbanded", reason)
    return ctx.result_of(done, "team", "status", departed_members=departed)
