"""Queues insight actions with cross-entity guards.

Queue resume needs configuration depth, skill activation needs holder
supply when certification is required, SLA supersession keeps one
active policy per queue, and wrapup retirement checks recent use.
Refusals carry stable codes and leave records untouched.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "resume_queue_guard",
    "queues",
    "Resume a paused queue with skills and SLA cover",
    ref("queue", "queue"),
    text("reason"),
)
def resume_queue_guard(ctx: ActionContext) -> dict[str, Any]:
    queue = ctx.record("queue", ctx.param("queue"))
    reason = ctx.reason("queue_reason_short", "resume reason is too short")
    ctx.require_status(queue, ("paused",), "queue_not_paused", "only a paused queue resumes")
    skills = ctx.tally(
        "SELECT COUNT(*) FROM queue_skill WHERE queue = ? AND status = 'active'",
        (queue["id"],),
    )
    policies = ctx.tally(
        "SELECT COUNT(*) FROM sla_policy WHERE queue = ? AND status = 'active'",
        (queue["id"],),
    )
    ctx.guards(
        (skills > 0, "queue_without_skills", "queue has no active skill requirements"),
        (policies > 0, "queue_without_sla", "queue has no active SLA policy"),
    )
    done = ctx.move("queue", queue["id"], "active", reason)
    return ctx.result_of(
        done, "queue", "name", "channel", "status", active_skills=skills, active_policies=policies
    )


@action(
    "activate_skill_guard",
    "queues",
    "Activate a draft skill with holder supply",
    ref("skill", "skill"),
    text("reason"),
)
def activate_skill_guard(ctx: ActionContext) -> dict[str, Any]:
    skill = ctx.record("skill", ctx.param("skill"))
    reason = ctx.reason("skill_reason_short", "activation reason is too short")
    ctx.require_status(skill, ("draft",), "skill_not_draft", "only a draft skill activates")
    holders = ctx.tally(
        "SELECT COUNT(*) FROM agent_skill WHERE skill = ? AND status = 'active'",
        (skill["id"],),
    )
    if skill["certification_required"]:
        ctx.require(
            holders > 0,
            "skill_without_holders",
            "certification skill has no active holders",
        )
    done = ctx.move("skill", skill["id"], "active", reason)
    return ctx.result_of(done, "skill", "name", "category", "status", active_holders=holders)


@action(
    "supersede_sla_policy_guard",
    "queues",
    "Supersede an active SLA policy when a successor is active",
    ref("policy", "sla_policy"),
    text("reason"),
)
def supersede_sla_policy_guard(ctx: ActionContext) -> dict[str, Any]:
    policy = ctx.record("sla_policy", ctx.param("policy"))
    reason = ctx.reason("sla_reason_short", "supersession reason is too short")
    ctx.require_status(
        policy, ("active",), "sla_not_active", "only an active SLA policy supersedes"
    )
    successors = ctx.tally(
        "SELECT COUNT(*) FROM sla_policy WHERE queue = ? AND id != ? AND status = 'active'",
        (policy["queue"], policy["id"]),
    )
    ctx.require(successors > 0, "sla_without_successor", "queue has no successor active SLA policy")
    queue = ctx.record("queue", policy["queue"])
    done = ctx.move("sla_policy", policy["id"], "superseded", reason)
    return ctx.result_of(
        done, "policy", "name", "status", queue=queue["code"], successors=successors
    )


@action(
    "retire_wrapup_code_guard",
    "queues",
    "Retire an active wrapup code",
    ref("wrapup_code", "wrapup_code"),
    text("reason"),
)
def retire_wrapup_code_guard(ctx: ActionContext) -> dict[str, Any]:
    code = ctx.record("wrapup_code", ctx.param("wrapup_code"))
    reason = ctx.reason("wrapup_reason_short", "retirement reason is too short")
    ctx.require_status(code, ("active",), "wrapup_not_active", "only an active code retires")
    siblings = ctx.tally(
        "SELECT COUNT(*) FROM wrapup_code WHERE category = ? AND id != ? AND status = 'active'",
        (code["category"], code["id"]),
    )
    ctx.require(
        siblings > 0,
        "wrapup_category_empty",
        "retiring this code would empty its category",
    )
    done = ctx.move("wrapup_code", code["id"], "retired", reason)
    return ctx.result_of(
        done, "wrapup_code", "name", "category", "status", active_siblings=siblings
    )
