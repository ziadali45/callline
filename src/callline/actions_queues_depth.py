"""Queues depth actions with cross-entity guards."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "activate_queue_guard",
    "queues",
    "Activate a planned queue with skills",
    ref("queue", "queue"),
    text("reason"),
)
def activate_queue_guard(ctx: ActionContext) -> dict[str, Any]:
    queue = ctx.record("queue", ctx.param("queue"))
    reason = ctx.reason("activate_reason_short", "activate reason is too short")
    ctx.require_status(queue, ("planned",), "queue_not_planned", "only planned activates")
    skills = ctx.tally(
        "SELECT COUNT(*) FROM queue_skill WHERE queue = ? AND status = 'active'", (queue["id"],)
    )
    ctx.require(skills > 0, "queue_no_skills", "queue has no active skills")
    done = ctx.move("queue", queue["id"], "active", reason)
    return ctx.result_of(done, "queue", "name", "channel", "status", skills=skills)


@action(
    "retire_disposition_depth_guard",
    "queues",
    "Retire an active disposition",
    ref("disposition", "disposition"),
    text("reason"),
)
def retire_disposition_depth_guard(ctx: ActionContext) -> dict[str, Any]:
    item = ctx.record("disposition", ctx.param("disposition"))
    reason = ctx.reason("retire_reason_short", "retire reason is too short")
    ctx.require_status(item, ("active",), "disposition_retired", "disposition already retired")
    done = ctx.move("disposition", item["id"], "retired", reason)
    return ctx.result_of(done, "disposition", "name", "category", "status")


@action(
    "activate_sla_policy_depth_guard",
    "queues",
    "Activate a draft SLA policy",
    ref("policy", "sla_policy"),
    text("reason"),
)
def activate_sla_policy_depth_guard(ctx: ActionContext) -> dict[str, Any]:
    policy = ctx.record("sla_policy", ctx.param("policy"))
    reason = ctx.reason("activate_reason_short", "activate reason is too short")
    ctx.require_status(policy, ("draft",), "policy_not_draft", "only draft activates")
    done = ctx.move("sla_policy", policy["id"], "active", reason)
    return ctx.result_of(done, "policy", "name", "status", answer_pct=done["answer_pct"])


@action(
    "retire_queue_skill_guard",
    "queues",
    "Retire an active queue skill",
    ref("requirement", "queue_skill"),
    text("reason"),
)
def retire_queue_skill_guard(ctx: ActionContext) -> dict[str, Any]:
    item = ctx.record("queue_skill", ctx.param("requirement"))
    reason = ctx.reason("retire_reason_short", "retire reason is too short")
    ctx.require_status(item, ("active",), "requirement_retired", "requirement already retired")
    done = ctx.move("queue_skill", item["id"], "retired", reason)
    return ctx.result_of(done, "requirement", "status", minimum_level=done["minimum_level"])
