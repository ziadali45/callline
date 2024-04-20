"""Service desk actions with cross-entity guards.

Each handler checks the records around its target before moving
anything: a reopen needs a finished ticket with no live successor, an
overdue escalation needs the due time actually passed, assignment
needs the queue's skills covered, and a detractor survey earns a
callback before it can be actioned. Refusals carry stable codes and
leave every record untouched inside the action transaction.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ActionSpec, choice, count, ref, text


@action(
    ActionSpec(
        "reopen_ticket",
        "interactions",
        "Reopen a finished ticket as a linked successor",
        "reopen_ticket",
        (ref("ticket", "ticket"), text("opened_at"), text("due_at"), text("reason")),
    )
)
def reopen_ticket(ctx: ActionContext) -> dict[str, Any]:
    ticket = ctx.record("ticket", ctx.param("ticket"))
    ctx.require(
        ticket["status"] in ("resolved", "closed"),
        "ticket_not_finished",
        "only a resolved or closed ticket can be reopened",
    )
    ctx.require(
        str(ctx.param("due_at")) >= str(ctx.param("opened_at")),
        "reopen_due_before_opened",
        "reopened ticket due time is before it opened",
    )
    live = ctx.tally(
        "SELECT COUNT(*) FROM ticket WHERE queue = ? AND customer_ref = ? "
        "AND subject = ? AND status NOT IN ('resolved', 'closed')",
        (ticket["queue"], ticket["customer_ref"], f"Reopened: {ticket['subject']}"),
    )
    ctx.require(live == 0, "reopen_already_open", "a reopened successor is already open")
    values: dict[str, Any] = {
        "queue": ticket["queue"],
        "subject": f"Reopened: {ticket['subject']}",
        "priority": ticket["priority"],
        "opened_at": ctx.param("opened_at"),
        "due_at": ctx.param("due_at"),
        "customer_ref": ticket["customer_ref"],
    }
    if ticket["agent"] is not None:
        values["agent"] = ticket["agent"]
    successor = ctx.create("ticket", values)
    if ticket["agent"] is not None:
        successor = ctx.move("ticket", successor["id"], "assigned", str(ctx.param("reason")))
    return {
        "ticket": successor["code"],
        "reopened_from": ticket["code"],
        "status": successor["status"],
        "priority": successor["priority"],
    }


@action(
    ActionSpec(
        "escalate_overdue_ticket",
        "interactions",
        "Escalate a ticket whose due time has passed",
        "escalate_overdue_ticket",
        (
            ref("ticket", "ticket"),
            ref("raised_by", "agent"),
            count("level", minimum=1, maximum=3),
            text("reason"),
            text("raised_at"),
        ),
    )
)
def escalate_overdue_ticket(ctx: ActionContext) -> dict[str, Any]:
    ticket = ctx.record("ticket", ctx.param("ticket"))
    ctx.require(
        ticket["status"] not in ("resolved", "closed"),
        "ticket_finished",
        "a finished ticket cannot be escalated",
    )
    ctx.require(
        str(ticket["due_at"]) < str(ctx.param("raised_at")),
        "ticket_not_overdue",
        "ticket due time has not passed yet",
    )
    covering = ctx.tally(
        "SELECT COUNT(*) FROM escalation WHERE ticket = ? AND status != 'resolved' AND level >= ?",
        (ticket["id"], ctx.param("level")),
    )
    ctx.require(
        covering == 0,
        "escalation_already_open",
        "an open escalation at this level or higher already covers the ticket",
    )
    escalation = ctx.create(
        "escalation",
        {
            "ticket": ticket["id"],
            "raised_by": ctx.param("raised_by"),
            "level": ctx.param("level"),
            "reason": ctx.param("reason"),
            "raised_at": ctx.param("raised_at"),
        },
    )
    return {
        "escalation": escalation["code"],
        "ticket": ticket["code"],
        "level": escalation["level"],
        "status": escalation["status"],
    }


@action(
    ActionSpec(
        "complete_callback_with_outcome",
        "interactions",
        "Complete or fail a callback with a recorded outcome",
        "complete_callback_with_outcome",
        (ref("callback", "callback"), choice("outcome", "completed", "failed"), text("reason")),
    )
)
def complete_callback_with_outcome(ctx: ActionContext) -> dict[str, Any]:
    callback = ctx.record("callback", ctx.param("callback"))
    ctx.require(
        callback["status"] in ("scheduled", "due"),
        "callback_closed",
        "callback is already finished or cancelled",
    )
    ctx.require(
        int(callback["attempts"]) < 5,
        "callback_attempts_exhausted",
        "callbacks stop after five attempts",
    )
    updated = ctx.update("callback", callback["id"], {"attempts": callback["attempts"] + 1})
    done = ctx.move_through(
        "callback", updated, "due", str(ctx.param("outcome")), str(ctx.param("reason"))
    )
    return {
        "callback": done["code"],
        "status": done["status"],
        "attempts": done["attempts"],
        "outcome": ctx.param("outcome"),
    }


@action(
    ActionSpec(
        "assign_ticket_to_agent",
        "interactions",
        "Assign a ticket to an agent covering the queue skills",
        "assign_ticket_to_agent",
        (ref("ticket", "ticket"), ref("agent", "agent")),
    )
)
def assign_ticket_to_agent(ctx: ActionContext) -> dict[str, Any]:
    ticket = ctx.record("ticket", ctx.param("ticket"))
    agent = ctx.record("agent", ctx.param("agent"))
    ctx.require(
        ticket["status"] not in ("resolved", "closed"),
        "ticket_finished",
        "a finished ticket cannot be assigned",
    )
    ctx.require(
        agent["status"] == "active",
        "agent_not_active",
        "only an active agent can take a ticket",
    )
    checked = ctx.tally(
        "SELECT COUNT(*) FROM queue_skill WHERE queue = ? AND status = 'active'",
        (ticket["queue"],),
    )
    missing = ctx.tally(
        "SELECT COUNT(*) FROM queue_skill qs WHERE qs.queue = ? AND qs.status = 'active' "
        "AND NOT EXISTS (SELECT 1 FROM agent_skill ask WHERE ask.agent = ? "
        "AND ask.skill = qs.skill AND ask.status = 'active' "
        "AND ask.level >= qs.minimum_level)",
        (ticket["queue"], agent["id"]),
    )
    ctx.require(
        missing == 0,
        "agent_skill_gap",
        f"agent misses {missing} of {checked} queue skill requirements",
    )
    assigned = ctx.update("ticket", ticket["id"], {"agent": agent["id"]})
    if assigned["status"] == "open":
        assigned = ctx.move("ticket", assigned["id"], "assigned")
    return {
        "ticket": assigned["code"],
        "agent": agent["code"],
        "status": assigned["status"],
        "queue_skills_checked": checked,
    }


@action(
    ActionSpec(
        "close_survey_actioned",
        "interactions",
        "Action a survey response, booking detractor follow-up",
        "close_survey_actioned",
        (ref("survey", "survey_response"), text("followup_due")),
    )
)
def close_survey_actioned(ctx: ActionContext) -> dict[str, Any]:
    survey = ctx.record("survey_response", ctx.param("survey"))
    ctx.require(
        survey["status"] != "actioned",
        "survey_already_actioned",
        "survey response is already actioned",
    )
    callback_code = ""
    if int(survey["score"]) <= 2:
        ctx.require(
            bool(survey["comment"]),
            "detractor_comment_missing",
            "a detractor survey needs a comment before follow-up",
        )
        ctx.require(
            survey["call"] is not None,
            "survey_call_missing",
            "a detractor survey needs its call to book follow-up",
        )
        call = ctx.record("call", survey["call"])
        callback = ctx.create(
            "callback",
            {
                "queue": call["queue"],
                "agent": survey["agent"],
                "phone_number": call["caller_number"],
                "due_at": ctx.param("followup_due"),
                "attempts": 0,
                "reason": f"Survey follow-up {survey['code']}",
            },
        )
        callback_code = str(callback["code"])
    done = ctx.move_through("survey_response", survey, "reviewed", "actioned")
    return {
        "survey": done["code"],
        "status": done["status"],
        "score": done["score"],
        "callback": callback_code,
    }
