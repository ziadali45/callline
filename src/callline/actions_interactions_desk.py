"""Interactions-desk actions: stable-code refusals before any write.

Each handler checks the records around its target first: a callback
promise is only pushed later, never pulled in or duplicated; an
escalation is acknowledged by someone other than its raiser and only
resolved once its ticket is finished; an interaction closes only when
resolved, answered, and free of open tickets; a call completes only
with an active disposition, booking the callback that disposition owes.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


def _reason(ctx: ActionContext, code: str) -> str:
    reason = str(ctx.param("reason")).strip()
    ctx.require(len(reason) >= 8, code, "a reason of at least eight characters is required")
    return reason


@action(
    "reschedule_callback_promise",
    "interactions",
    "Push a scheduled callback promise to a later time",
    ref("callback", "callback"),
    text("new_due_at"),
    text("as_of"),
    text("reason"),
)
def reschedule_callback_promise(ctx: ActionContext) -> dict[str, Any]:
    callback = ctx.record("callback", ctx.param("callback"))
    _reason(ctx, "callback_reason_short")
    ctx.require_status(
        callback, ("scheduled",), "callback_not_scheduled", "only a scheduled callback moves"
    )
    ctx.require(
        int(callback["attempts"]) < 5,
        "callback_attempts_exhausted",
        "callbacks stop after five attempts",
    )
    new_due = str(ctx.param("new_due_at"))
    ctx.require(
        new_due > str(ctx.param("as_of")),
        "callback_due_not_future",
        "new callback time is not in the future",
    )
    ctx.require(
        new_due > str(callback["due_at"]),
        "callback_due_not_extended",
        "a promise is only pushed later, never pulled in",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM callback WHERE queue = ? AND phone_number = ? AND id != ? "
        "AND status IN ('scheduled','due')",
        (callback["queue"], callback["phone_number"], callback["id"]),
        "callback_duplicate_open",
        "another open callback already covers this number on the queue",
    )
    done = ctx.update("callback", callback["id"], {"due_at": new_due})
    pushed = datetime.fromisoformat(new_due) - datetime.fromisoformat(str(callback["due_at"]))
    return {
        "callback": done["code"],
        "status": done["status"],
        "attempts": done["attempts"],
        "old_due_at": callback["due_at"],
        "new_due_at": done["due_at"],
        "pushed_hours": int(pushed.total_seconds()) // 3600,
    }


@action(
    "acknowledge_escalation_guard",
    "interactions",
    "Acknowledge an escalation by a second pair of hands",
    ref("escalation", "escalation"),
    ref("agent", "agent"),
    text("reason"),
)
def acknowledge_escalation_guard(ctx: ActionContext) -> dict[str, Any]:
    escalation = ctx.record("escalation", ctx.param("escalation"))
    agent = ctx.record("agent", ctx.param("agent"))
    reason = _reason(ctx, "escalation_reason_short")
    ctx.require_status(
        escalation, ("raised",), "escalation_not_raised", "only a raised escalation is acked"
    )
    ctx.require(agent["status"] == "active", "agent_not_active", "only an active agent acks")
    ctx.require(
        agent["id"] != escalation["raised_by"],
        "escalation_self_acknowledge",
        "the raiser cannot acknowledge their own escalation",
    )
    ticket = ctx.record("ticket", escalation["ticket"])
    ctx.require(
        ticket["status"] not in ("resolved", "closed"),
        "escalation_ticket_finished",
        "the ticket behind this escalation is already finished",
    )
    done = ctx.move("escalation", escalation["id"], "acknowledged", reason)
    return {
        "escalation": done["code"],
        "status": done["status"],
        "level": done["level"],
        "ticket": ticket["code"],
        "acknowledged_by": agent["code"],
    }


@action(
    "resolve_escalation_guard",
    "interactions",
    "Resolve an acknowledged escalation on a finished ticket",
    ref("escalation", "escalation"),
    text("reason"),
)
def resolve_escalation_guard(ctx: ActionContext) -> dict[str, Any]:
    escalation = ctx.record("escalation", ctx.param("escalation"))
    reason = _reason(ctx, "escalation_reason_short")
    ctx.require_status(
        escalation,
        ("acknowledged",),
        "escalation_not_acknowledged",
        "only an acknowledged escalation resolves",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM escalation WHERE ticket = ? AND id != ? "
        "AND status != 'resolved' AND level > ?",
        (escalation["ticket"], escalation["id"], escalation["level"]),
        "escalation_higher_open",
        "a higher open escalation still covers this ticket",
    )
    ticket = ctx.record("ticket", escalation["ticket"])
    ctx.require(
        ticket["status"] in ("resolved", "closed"),
        "escalation_ticket_open",
        "the ticket behind this escalation is still open",
    )
    done = ctx.move("escalation", escalation["id"], "resolved", reason)
    remaining = ctx.tally(
        "SELECT COUNT(*) FROM escalation WHERE ticket = ? AND status != 'resolved'",
        (escalation["ticket"],),
    )
    return {
        "escalation": done["code"],
        "status": done["status"],
        "level": done["level"],
        "ticket": ticket["code"],
        "remaining_open": remaining,
    }


@action(
    "close_interaction_guard",
    "interactions",
    "Close a resolved digital interaction with no open ticket",
    ref("interaction", "interaction"),
    text("reason"),
)
def close_interaction_guard(ctx: ActionContext) -> dict[str, Any]:
    interaction = ctx.record("interaction", ctx.param("interaction"))
    reason = _reason(ctx, "interaction_reason_short")
    ctx.require_status(
        interaction,
        ("open", "pending"),
        "interaction_already_finished",
        "only an open or pending interaction closes here",
    )
    ctx.require(
        int(interaction["resolved"]) == 1,
        "interaction_not_resolved",
        "an unresolved interaction cannot be closed",
    )
    ctx.require(
        interaction["first_response_seconds"] is not None,
        "interaction_unanswered",
        "an unanswered interaction cannot be closed as resolved",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM ticket WHERE queue = ? AND customer_ref = ? "
        "AND status NOT IN ('resolved','closed')",
        (interaction["queue"], interaction["customer_ref"]),
        "interaction_open_ticket",
        "an open ticket still covers this customer on the queue",
    )
    done = ctx.move_through("interaction", interaction, "resolved", "closed", reason)
    return {
        "interaction": done["code"],
        "status": done["status"],
        "channel": done["channel"],
        "customer_ref": done["customer_ref"],
    }


@action(
    "complete_call_disposition_guard",
    "interactions",
    "Complete an answered call under an active disposition",
    ref("call", "call"),
    ref("disposition", "disposition"),
    text("callback_due", required=False),
    text("reason"),
)
def complete_call_disposition_guard(ctx: ActionContext) -> dict[str, Any]:
    call = ctx.record("call", ctx.param("call"))
    disposition = ctx.record("disposition", ctx.param("disposition"))
    reason = _reason(ctx, "disposition_reason_short")
    ctx.require_status(
        call, ("answered",), "call_not_answered", "only an answered call completes here"
    )
    ctx.require(
        disposition["status"] == "active",
        "disposition_retired",
        "a retired disposition cannot close a call",
    )
    ctx.require(int(call["talk_seconds"]) > 0, "call_no_talk", "a completed call needs talk")
    callback_due = ctx.param("callback_due")
    if int(disposition["requires_callback"]) == 1:
        ctx.require(
            bool(callback_due), "callback_due_missing", "this disposition owes a callback time"
        )
        ctx.require(
            str(callback_due) > str(call["started_at"]),
            "callback_due_before_call",
            "the owed callback predates the call itself",
        )
        ctx.require_zero(
            "SELECT COUNT(*) FROM callback WHERE queue = ? AND phone_number = ? "
            "AND status IN ('scheduled','due')",
            (call["queue"], call["caller_number"]),
            "callback_already_open",
            "an open callback already covers this caller on the queue",
        )
    if int(disposition["counts_as_sale"]) == 1:
        ctx.require(call["agent"] is not None, "sale_agent_missing", "a sale call needs its agent")
    ctx.update("call", call["id"], {"disposition": disposition["id"]})
    done = ctx.move("call", call["id"], "completed", reason)
    callback_code = ""
    if int(disposition["requires_callback"]) == 1:
        values: dict[str, Any] = {
            "queue": call["queue"],
            "phone_number": call["caller_number"],
            "due_at": callback_due,
            "attempts": 0,
            "reason": f"Callback owed by {done['code']}",
        }
        if call["agent"] is not None:
            values["agent"] = call["agent"]
        callback_code = str(ctx.create("callback", values)["code"])
    return {
        "call": done["code"],
        "status": done["status"],
        "disposition": disposition["code"],
        "handle_seconds": int(done["talk_seconds"]) + int(done["wrapup_seconds"]),
        "callback": callback_code,
    }
