"""Interactions review actions: ticket closure and callback completion.

Closure refuses while an escalation is still open; callback
completion refuses once attempts reach the declared maximum.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import count, ref, text


@action(
    "close_ticket_review_guard",
    "interactions",
    "Close a resolved ticket with no open escalations",
    ref("ticket", "ticket"),
    text("reason"),
)
def close_ticket_review_guard(ctx: ActionContext) -> dict[str, Any]:
    ticket = ctx.record("ticket", ctx.param("ticket"))
    reason = ctx.reason("ticket_close_reason_short")
    ctx.require_status(
        ticket, ("resolved",), "ticket_not_resolved", "only a resolved ticket can close"
    )
    open_escalations = ctx.tally(
        "SELECT COUNT(*) FROM escalation WHERE ticket = ? AND status IN ('raised','acknowledged')",
        (ticket["id"],),
    )
    ctx.require(
        open_escalations == 0,
        "ticket_escalation_open",
        "ticket still has an open escalation",
    )
    done = ctx.move("ticket", ticket["id"], "closed", reason)
    return ctx.result_of(done, "ticket", "status", open_escalations=open_escalations)


@action(
    "complete_callback_review_guard",
    "interactions",
    "Complete a due callback below its attempt maximum",
    ref("callback", "callback"),
    count("max_attempts", minimum=1),
    text("reason"),
)
def complete_callback_review_guard(ctx: ActionContext) -> dict[str, Any]:
    callback = ctx.record("callback", ctx.param("callback"))
    reason = ctx.reason("callback_reason_short")
    ctx.require_status(callback, ("due",), "callback_not_due", "only a due callback can complete")
    ctx.require(
        int(callback["attempts"]) < int(ctx.param("max_attempts")),
        "callback_attempts_exhausted",
        "callback attempts have reached the maximum",
    )
    done = ctx.move("callback", callback["id"], "completed", reason)
    return ctx.result_of(
        done, "callback", "status", "attempts", max_attempts=ctx.param("max_attempts")
    )
