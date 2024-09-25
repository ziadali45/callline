"""Queues-desk actions: stable-code refusals before any write."""

from __future__ import annotations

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
