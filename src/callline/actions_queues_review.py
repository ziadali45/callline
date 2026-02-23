"""Queues review actions: quiet-queue retirement and SLA supersession.

Retirement refuses while shifts are still scheduled or an SLA policy
is active; supersession requires a newer draft policy for the queue.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "retire_queue_review_guard",
    "queues",
    "Retire a paused queue with no upcoming shifts or active SLA",
    ref("queue", "queue"),
    text("reason"),
)
def retire_queue_review_guard(ctx: ActionContext) -> dict[str, Any]:
    queue = ctx.record("queue", ctx.param("queue"))
    reason = ctx.reason("queue_retire_reason_short")
    ctx.require_status(queue, ("paused",), "queue_not_paused", "only a paused queue can be retired")
    upcoming = ctx.tally(
        "SELECT COUNT(*) FROM shift WHERE queue = ? AND status IN ('scheduled','in_progress')",
        (queue["id"],),
    )
    ctx.require(upcoming == 0, "queue_shifts_upcoming", "queue still has upcoming shifts")
    active_sla = ctx.tally(
        "SELECT COUNT(*) FROM sla_policy WHERE queue = ? AND status = 'active'",
        (queue["id"],),
    )
    ctx.require(active_sla == 0, "queue_sla_active", "queue still has an active SLA policy")
    done = ctx.move("queue", queue["id"], "retired", reason)
    return ctx.result_of(done, "queue", "status", upcoming_shifts=upcoming)


@action(
    "supersede_sla_review_guard",
    "queues",
    "Supersede an active SLA policy replaced by a newer draft",
    ref("sla_policy", "sla_policy"),
    text("reason"),
)
def supersede_sla_review_guard(ctx: ActionContext) -> dict[str, Any]:
    policy = ctx.record("sla_policy", ctx.param("sla_policy"))
    reason = ctx.reason("sla_supersede_reason_short")
    ctx.require_status(
        policy, ("active",), "sla_not_active", "only an active SLA policy can be superseded"
    )
    replacements = ctx.tally(
        "SELECT COUNT(*) FROM sla_policy WHERE queue = ? AND id > ? AND status = 'draft'",
        (policy["queue"], policy["id"]),
    )
    ctx.require(
        replacements > 0,
        "sla_no_replacement",
        "no newer draft SLA policy exists for this queue",
    )
    done = ctx.move("sla_policy", policy["id"], "superseded", reason)
    return ctx.result_of(done, "sla_policy", "status", replacements=replacements)
