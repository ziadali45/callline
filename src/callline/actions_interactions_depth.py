"""Interactions depth actions with cross-entity guards."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "ring_call_guard", "interactions", "Ring a queued call", ref("call", "call"), text("reason")
)
def ring_call_guard(ctx: ActionContext) -> dict[str, Any]:
    call = ctx.record("call", ctx.param("call"))
    reason = ctx.reason("ring_reason_short", "ring reason is too short")
    ctx.require_status(call, ("queued",), "call_not_queued", "only queued rings")
    done = ctx.move("call", call["id"], "ringing", reason)
    return ctx.result_of(done, "call", "status", "wait_seconds")


@action(
    "pend_interaction_guard",
    "interactions",
    "Pend an open interaction",
    ref("interaction", "interaction"),
    text("reason"),
)
def pend_interaction_guard(ctx: ActionContext) -> dict[str, Any]:
    item = ctx.record("interaction", ctx.param("interaction"))
    reason = ctx.reason("pend_reason_short", "pend reason is too short")
    ctx.require_status(item, ("open",), "interaction_not_open", "only open pends")
    done = ctx.move("interaction", item["id"], "pending", reason)
    return ctx.result_of(done, "interaction", "channel", "status")


@action(
    "due_callback_guard",
    "interactions",
    "Mark a scheduled callback due",
    ref("callback", "callback"),
    text("reason"),
)
def due_callback_guard(ctx: ActionContext) -> dict[str, Any]:
    callback = ctx.record("callback", ctx.param("callback"))
    reason = ctx.reason("due_reason_short", "due reason is too short")
    ctx.require_status(
        callback, ("scheduled",), "callback_not_scheduled", "only scheduled becomes due"
    )
    done = ctx.move("callback", callback["id"], "due", reason)
    return ctx.result_of(done, "callback", "status", "attempts")


@action(
    "acknowledge_escalation_depth_guard",
    "interactions",
    "Acknowledge a raised escalation",
    ref("escalation", "escalation"),
    text("reason"),
)
def acknowledge_escalation_depth_guard(ctx: ActionContext) -> dict[str, Any]:
    escalation = ctx.record("escalation", ctx.param("escalation"))
    reason = ctx.reason("ack_reason_short", "acknowledge reason is too short")
    ctx.require_status(escalation, ("raised",), "escalation_not_raised", "only raised acknowledges")
    done = ctx.move("escalation", escalation["id"], "acknowledged", reason)
    return ctx.result_of(done, "escalation", "level", "status")
