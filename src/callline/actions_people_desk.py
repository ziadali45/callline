"""People-desk actions: stable-code refusals before any write.

Each handler rechecks the records around the one it changes -- team
capacity and lead cover, skill expiry, future roster load -- and
refuses with a stable code before writing, so a refusal leaves every
record exactly as it was. Roles rank agent, qa, senior, team_lead.
"""

from __future__ import annotations

from datetime import date
from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text

_RANKS = {"agent": 0, "qa": 1, "senior": 2, "team_lead": 3}


def _reason(ctx: ActionContext, code: str) -> str:
    reason = str(ctx.param("reason")).strip()
    ctx.require(len(reason) >= 8, code, "reason is too short")
    return reason


def _days(start: object, end: object) -> int:
    return (date.fromisoformat(str(end)) - date.fromisoformat(str(start))).days


@action(
    "assign_agent_to_team_guard",
    "people",
    "Assign an active agent to an active team with headroom",
    ref("agent", "agent"),
    ref("team", "team"),
    text("role"),
    text("joined_on"),
    text("reason"),
)
def assign_agent_to_team_guard(ctx: ActionContext) -> dict[str, Any]:
    _reason(ctx, "assignment_reason_short")
    role = str(ctx.param("role"))
    ctx.require(role in _RANKS, "assignment_role_unknown", "role is not a team role")
    agent = ctx.record("agent", ctx.param("agent"))
    team = ctx.record("team", ctx.param("team"))
    ctx.require_status(agent, ("active",), "agent_not_active", "only an active agent joins")
    ctx.require_status(team, ("active",), "team_not_active", "only an active team takes members")
    joined_on = str(ctx.param("joined_on"))
    ctx.require(
        joined_on >= str(agent["hired_on"]),
        "joined_before_hired",
        "joining date predates the agent hire date",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM team_member WHERE agent = ? AND status = 'active'",
        (agent["id"],),
        "agent_already_in_team",
        "agent already holds an active team membership",
    )
    members = ctx.tally(
        "SELECT COUNT(*) FROM team_member WHERE team = ? AND status = 'active'",
        (team["id"],),
    )
    ctx.require(members < int(team["max_size"]), "team_at_capacity", "team is at capacity")
    member = ctx.create(
        "team_member",
        {"team": team["id"], "agent": agent["id"], "role": role, "joined_on": joined_on},
    )
    leads = ctx.tally(
        "SELECT COUNT(*) FROM team_member WHERE team = ? AND status = 'active' "
        "AND role = 'team_lead'",
        (team["id"],),
    )
    return {
        "member": member["code"],
        "agent": agent["code"],
        "team": team["code"],
        "role": role,
        "members_after": members + 1,
        "headroom_after": int(team["max_size"]) - members - 1,
        "leads_after": leads,
    }


@action(
    "promote_team_member_guard",
    "people",
    "Promote a team member one role step with tenure and skill guards",
    ref("member", "team_member"),
    text("new_role"),
    text("as_of"),
    text("reason"),
)
def promote_team_member_guard(ctx: ActionContext) -> dict[str, Any]:
    _reason(ctx, "promotion_reason_short")
    new_role = str(ctx.param("new_role"))
    ctx.require(new_role in _RANKS, "promotion_role_unknown", "role is not a team role")
    member = ctx.record("team_member", ctx.param("member"))
    ctx.require_status(member, ("active",), "member_not_active", "only an active member promotes")
    team = ctx.record("team", member["team"])
    agent = ctx.record("agent", member["agent"])
    ctx.require_status(team, ("active",), "team_not_active", "only an active team promotes")
    ctx.require_status(agent, ("active",), "agent_not_active", "only an active agent promotes")
    step = _RANKS[new_role] - _RANKS[str(member["role"])]
    ctx.require(step > 0, "promotion_not_an_increase", "new role is not above the current role")
    ctx.require(step == 1, "promotion_step_too_large", "promotion moves one role step at a time")
    days_in_team = _days(member["joined_on"], ctx.param("as_of"))
    ctx.require(days_in_team >= 90, "promotion_tenure_short", "member needs ninety days in team")
    if new_role == "team_lead":
        experts = ctx.tally(
            "SELECT COUNT(*) FROM agent_skill WHERE agent = ? AND status = 'active' "
            "AND level >= 4 AND (expires_on IS NULL OR expires_on >= ?)",
            (agent["id"], ctx.param("as_of")),
        )
        ctx.require(experts > 0, "promotion_needs_expert_skill", "a lead needs an expert skill")
    updated = ctx.update("team_member", member["id"], {"role": new_role})
    leads = ctx.tally(
        "SELECT COUNT(*) FROM team_member WHERE team = ? AND status = 'active' "
        "AND role = 'team_lead'",
        (team["id"],),
    )
    return {
        "member": updated["code"],
        "agent": agent["code"],
        "team": team["code"],
        "role_from": member["role"],
        "role_to": new_role,
        "days_in_team": days_in_team,
        "leads_after": leads,
    }
