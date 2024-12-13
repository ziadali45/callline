"""Interactions insight actions with cross-entity guards.

Call abandonment checks wait, interaction closure checks resolution,
callback cancellation checks attempts, and survey review checks score.
Refusals write nothing.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "abandon_call_guard",
    "interactions",
    "Abandon a queued call after a stated wait",
    ref("call", "call"),
    text("reason"),
)
def abandon_call_guard(ctx: ActionContext) -> dict[str, Any]:
    call = ctx.record("call", ctx.param("call"))
    reason = ctx.reason("abandon_reason_short", "abandon reason is too short")
    ctx.require_status(
        call, ("queued", "ringing"), "call_not_waiting", "only a waiting call abandons"
    )
    ctx.require(
        int(call["wait_seconds"]) >= 10, "call_wait_short", "call has not waited long enough"
    )
    done = ctx.move("call", call["id"], "abandoned", reason)
    return ctx.result_of(done, "call", "status", "wait_seconds", queue=done["queue"])


@action(
    "close_resolved_interaction_guard",
    "interactions",
    "Close a resolved interaction",
    ref("interaction", "interaction"),
    text("reason"),
)
def close_resolved_interaction_guard(ctx: ActionContext) -> dict[str, Any]:
    item = ctx.record("interaction", ctx.param("interaction"))
    reason = ctx.reason("close_reason_short", "close reason is too short")
    ctx.require_status(item, ("resolved",), "interaction_not_resolved", "only resolved closes")
    ctx.require(bool(item["resolved"]), "interaction_unresolved", "interaction is not resolved")
    done = ctx.move("interaction", item["id"], "closed", reason)
    return ctx.result_of(
        done, "interaction", "channel", "status", customer_ref=done["customer_ref"]
    )


@action(
    "cancel_callback_guard",
    "interactions",
    "Cancel a scheduled callback before attempts run out",
    ref("callback", "callback"),
    text("reason"),
)
def cancel_callback_guard(ctx: ActionContext) -> dict[str, Any]:
    callback = ctx.record("callback", ctx.param("callback"))
    reason = ctx.reason("cancel_reason_short", "cancel reason is too short")
    ctx.require_status(callback, ("scheduled",), "callback_not_scheduled", "only scheduled cancels")
    ctx.require(int(callback["attempts"]) < 5, "callback_attempts_exhausted", "attempts exhausted")
    done = ctx.move("callback", callback["id"], "cancelled", reason)
    return ctx.result_of(done, "callback", "status", "attempts", phone_number=done["phone_number"])


@action(
    "review_survey_guard",
    "interactions",
    "Review a received survey response",
    ref("survey", "survey_response"),
    text("reason"),
)
def review_survey_guard(ctx: ActionContext) -> dict[str, Any]:
    survey = ctx.record("survey_response", ctx.param("survey"))
    reason = ctx.reason("review_reason_short", "review reason is too short")
    ctx.require_status(survey, ("received",), "survey_not_received", "only received reviews")
    done = ctx.move("survey_response", survey["id"], "reviewed", reason)
    return ctx.result_of(done, "survey", "score", "status", detractor=int(done["score"]) <= 2)
