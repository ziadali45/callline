"""Queues-desk actions: stable-code refusals before any write."""

from __future__ import annotations

from datetime import date
from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


def _reason(ctx: ActionContext, code: str, message: str) -> str:
    reason = str(ctx.param("reason")).strip()
    ctx.require(len(reason) >= 8, code, message)
    return reason


@action(
    "pause_queue_guard",
    "queues",
    "Pause an active queue with no open calls or live overflow inbound",
    ref("queue", "queue"),
    text("reason"),
)
def pause_queue_guard(ctx: ActionContext) -> dict[str, Any]:
    queue = ctx.record("queue", ctx.param("queue"))
    reason = _reason(ctx, "queue_pause_reason_short", "pause reason is too short")
    ctx.require_status(queue, ("active",), "queue_not_active", "only an active queue pauses")
    ctx.require_zero(
        "SELECT COUNT(*) FROM call WHERE queue = ? AND status IN ('queued', 'ringing', 'answered')",
        (queue["id"],),
        "queue_has_open_calls",
        "queue still has open calls",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM queue WHERE overflow_queue = ? AND status = 'active'",
        (queue["id"],),
        "queue_is_overflow_target",
        "an active queue overflows into this queue",
    )
    done = ctx.move("queue", queue["id"], "paused", reason)
    return {
        "queue": done["code"],
        "status_from": queue["status"],
        "status": done["status"],
        "active_skills": ctx.tally(
            "SELECT COUNT(*) FROM queue_skill WHERE queue = ? AND status = 'active'",
            (queue["id"],),
        ),
        "active_policies": ctx.tally(
            "SELECT COUNT(*) FROM sla_policy WHERE queue = ? AND status = 'active'",
            (queue["id"],),
        ),
        "inbound_overflow_queues": ctx.tally(
            "SELECT COUNT(*) FROM queue WHERE overflow_queue = ? AND status != 'retired'",
            (queue["id"],),
        ),
    }


@action(
    "activate_sla_policy_guard",
    "queues",
    "Activate a draft SLA policy, superseding the queue's active policies",
    ref("policy", "sla_policy"),
    text("reason"),
)
def activate_sla_policy_guard(ctx: ActionContext) -> dict[str, Any]:
    policy = ctx.record("sla_policy", ctx.param("policy"))
    reason = _reason(ctx, "sla_activation_reason_short", "activation reason is too short")
    ctx.require_status(
        policy, ("draft",), "sla_policy_not_draft", "only a draft SLA policy activates"
    )
    queue = ctx.record("queue", policy["queue"])
    ctx.require_status(queue, ("active",), "sla_queue_not_active", "SLA policy queue is not active")
    rows = ctx.store.conn.execute(
        "SELECT id, code, answer_within_seconds, answer_pct FROM sla_policy "
        "WHERE queue = ? AND status = 'active' ORDER BY code",
        (queue["id"],),
    ).fetchall()
    for row in rows:
        ctx.require(
            int(policy["answer_pct"]) >= int(row[3])
            and int(policy["answer_within_seconds"]) <= int(row[2]),
            "sla_policy_weaker",
            "draft policy is weaker than the active policy",
        )
    superseded = [str(row[1]) for row in rows]
    for row in rows:
        ctx.move("sla_policy", int(row[0]), "superseded", reason)
    done = ctx.move("sla_policy", policy["id"], "active", reason)
    return {
        "policy": done["code"],
        "queue": queue["code"],
        "status": done["status"],
        "superseded": superseded,
        "answer_within_seconds": done["answer_within_seconds"],
        "answer_pct": done["answer_pct"],
    }


@action(
    "retire_skill_guard",
    "queues",
    "Retire an active skill no live queue or agent still uses",
    ref("skill", "skill"),
    text("reason"),
)
def retire_skill_guard(ctx: ActionContext) -> dict[str, Any]:
    skill = ctx.record("skill", ctx.param("skill"))
    reason = _reason(ctx, "skill_retire_reason_short", "retirement reason is too short")
    ctx.require_status(skill, ("active",), "skill_not_active", "only an active skill retires")
    ctx.require_zero(
        "SELECT COUNT(*) FROM queue_skill qs JOIN queue q ON q.id = qs.queue "
        "WHERE qs.skill = ? AND qs.status = 'active' AND q.status != 'retired'",
        (skill["id"],),
        "skill_in_queue_use",
        "a live queue still requires this skill",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM agent_skill WHERE skill = ? AND status = 'active'",
        (skill["id"],),
        "skill_has_holders",
        "agents still hold this skill",
    )
    done = ctx.move("skill", skill["id"], "retired", reason)
    return {
        "skill": done["code"],
        "status": done["status"],
        "queue_assignments": ctx.tally(
            "SELECT COUNT(*) FROM queue_skill WHERE skill = ?", (skill["id"],)
        ),
        "agent_holders": ctx.tally(
            "SELECT COUNT(*) FROM agent_skill WHERE skill = ?", (skill["id"],)
        ),
    }


@action(
    "retire_disposition_guard",
    "queues",
    "Retire an active disposition no call still uses",
    ref("disposition", "disposition"),
    text("reason"),
)
def retire_disposition_guard(ctx: ActionContext) -> dict[str, Any]:
    disposition = ctx.record("disposition", ctx.param("disposition"))
    reason = _reason(ctx, "disposition_retire_reason_short", "retirement reason is too short")
    ctx.require_status(
        disposition,
        ("active",),
        "disposition_not_active",
        "only an active disposition retires",
    )
    if int(disposition["requires_callback"]) == 1:
        ctx.require_zero(
            "SELECT COUNT(*) FROM call WHERE disposition = ? "
            "AND status IN ('queued', 'ringing', 'answered')",
            (disposition["id"],),
            "disposition_has_open_callbacks",
            "open calls still await this callback disposition",
        )
    ctx.require_zero(
        "SELECT COUNT(*) FROM call WHERE disposition = ?",
        (disposition["id"],),
        "disposition_in_use",
        "calls already carry this disposition",
    )
    done = ctx.move("disposition", disposition["id"], "retired", reason)
    return {
        "disposition": done["code"],
        "category": done["category"],
        "status": done["status"],
        "counts_as_sale": bool(done["counts_as_sale"]),
    }


@action(
    "approve_staffing_plan_guard",
    "queues",
    "Approve a draft staffing plan inside the planning horizon",
    ref("plan", "staffing_plan"),
    text("as_of"),
    text("reason"),
)
def approve_staffing_plan_guard(ctx: ActionContext) -> dict[str, Any]:
    plan = ctx.record("staffing_plan", ctx.param("plan"))
    reason = _reason(ctx, "staffing_approval_reason_short", "approval reason is too short")
    ctx.require_status(
        plan, ("draft",), "staffing_plan_not_draft", "only a draft staffing plan approves"
    )
    days_until = (
        date.fromisoformat(str(plan["plan_date"])) - date.fromisoformat(str(ctx.param("as_of")))
    ).days
    ctx.require(days_until >= 0, "staffing_plan_in_past", "staffing plan date has passed")
    ctx.require(days_until <= 90, "staffing_plan_too_far", "staffing plan is beyond 90 days")
    queue = ctx.record("queue", plan["queue"])
    ctx.require_status(
        queue, ("active",), "staffing_queue_not_active", "staffing plan queue is not active"
    )
    effective = int(plan["planned_agents"]) * (100 - int(plan["shrinkage_pct"])) // 100
    ctx.require(
        effective >= int(plan["required_agents"]),
        "staffing_plan_understaffed",
        "planned agents do not cover required seats after shrinkage",
    )
    done = ctx.move("staffing_plan", plan["id"], "approved", reason)
    return {
        "plan": done["code"],
        "queue": queue["code"],
        "status": done["status"],
        "plan_date": done["plan_date"],
        "days_until": days_until,
        "required_agents": done["required_agents"],
        "planned_agents": done["planned_agents"],
        "effective_agents": effective,
        "coverage_bp": effective * 10000 // max(int(plan["required_agents"]), 1),
    }
