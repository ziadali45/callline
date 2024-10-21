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
from callline.specs import count, ref, text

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


@action(
    "renew_agent_skill_guard",
    "people",
    "Renew an active agent skill without downgrading it",
    ref("agent_skill", "agent_skill"),
    count("level", minimum=1, maximum=5),
    text("certified_on"),
    text("expires_on"),
    text("reason"),
)
def renew_agent_skill_guard(ctx: ActionContext) -> dict[str, Any]:
    _reason(ctx, "renewal_reason_short")
    level = int(ctx.param("level"))
    ctx.require(1 <= level <= 5, "renewal_level_out_of_range", "level must be between 1 and 5")
    record = ctx.record("agent_skill", ctx.param("agent_skill"))
    ctx.require_status(record, ("active",), "skill_not_active", "only an active skill renews")
    agent = ctx.record("agent", record["agent"])
    skill = ctx.record("skill", record["skill"])
    ctx.require_status(agent, ("active",), "agent_not_active", "only an active agent renews")
    ctx.require(
        level >= int(record["level"]),
        "renewal_level_downgrade",
        "renewal must not lower the certified level",
    )
    certified_on, expires_on = str(ctx.param("certified_on")), str(ctx.param("expires_on"))
    if record["certified_on"]:
        ctx.require(
            certified_on > str(record["certified_on"]),
            "renewal_not_newer",
            "certification must be newer than the current one",
        )
    ctx.require(
        expires_on > certified_on,
        "renewal_expiry_not_after_certification",
        "expiry must follow certification",
    )
    validity_days = _days(certified_on, expires_on)
    ctx.require(validity_days <= 730, "renewal_window_too_long", "validity exceeds two years")
    if record["expires_on"]:
        ctx.require(
            expires_on > str(record["expires_on"]),
            "renewal_expiry_not_extended",
            "renewal must extend the current expiry",
        )
    updated = ctx.update(
        "agent_skill",
        record["id"],
        {"level": level, "certified_on": certified_on, "expires_on": expires_on},
    )
    return {
        "agent_skill": updated["code"],
        "agent": agent["code"],
        "skill": skill["code"],
        "level_from": record["level"],
        "level_to": level,
        "certified_on": certified_on,
        "expires_on": expires_on,
        "validity_days": validity_days,
    }


@action(
    "retire_shift_pattern_guard",
    "people",
    "Retire a shift pattern with no future roster load",
    ref("pattern", "shift_pattern"),
    text("as_of"),
    text("reason"),
)
def retire_shift_pattern_guard(ctx: ActionContext) -> dict[str, Any]:
    reason = _reason(ctx, "retirement_reason_short")
    pattern = ctx.record("shift_pattern", ctx.param("pattern"))
    ctx.require_status(
        pattern,
        ("draft", "active"),
        "pattern_already_retired",
        "pattern is already retired",
    )
    future = ctx.tally(
        "SELECT COUNT(*) FROM roster_entry WHERE pattern = ? AND work_date >= ? "
        "AND status IN ('planned','published')",
        (pattern["id"], ctx.param("as_of")),
    )
    ctx.require(future == 0, "pattern_has_future_roster", "future roster entries use this pattern")
    past = ctx.tally(
        "SELECT COUNT(*) FROM roster_entry WHERE pattern = ? AND work_date < ?",
        (pattern["id"], ctx.param("as_of")),
    )
    agents = ctx.tally(
        "SELECT COUNT(DISTINCT agent) FROM roster_entry WHERE pattern = ?", (pattern["id"],)
    )
    done = ctx.move_through("shift_pattern", pattern, "active", "retired", reason)
    return {
        "pattern": done["code"],
        "status": done["status"],
        "future_entries": future,
        "past_entries": past,
        "agents": agents,
    }


@action(
    "disband_team_guard",
    "people",
    "Disband a team once future roster load clears",
    ref("team", "team"),
    text("as_of"),
    text("reason"),
)
def disband_team_guard(ctx: ActionContext) -> dict[str, Any]:
    reason = _reason(ctx, "disband_reason_short")
    team = ctx.record("team", ctx.param("team"))
    ctx.require_status(team, ("forming", "active"), "team_already_disbanded", "team is disbanded")
    future = ctx.tally(
        "SELECT COUNT(*) FROM roster_entry r JOIN team_member m ON m.agent = r.agent "
        "AND m.team = ? AND m.status = 'active' WHERE r.work_date >= ? "
        "AND r.status IN ('planned','published')",
        (team["id"], ctx.param("as_of")),
    )
    ctx.require(future == 0, "disband_blocked_by_future_roster", "members hold future roster")
    rows = ctx.store.conn.execute(
        "SELECT id, code, role FROM team_member WHERE team = ? AND status = 'active' ORDER BY code",
        (team["id"],),
    ).fetchall()
    leads = sum(row["role"] == "team_lead" for row in rows)
    ctx.require(not rows or leads > 0, "disband_needs_lead", "a staffed team needs a lead to close")
    codes = [str(row["code"]) for row in rows]
    for row in rows:
        ctx.move("team_member", int(row["id"]), "left", reason)
    done = ctx.move_through("team", team, "active", "disbanded", reason)
    return {
        "team": done["code"],
        "status": done["status"],
        "members_left": len(codes),
        "member_codes": codes,
        "leads_left": leads,
    }
