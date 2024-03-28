"""Actions over interactions, campaigns, clients, and compliance."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action, simple_move
from callline.specs import ActionSpec, count, money, ref, text

simple_move(
    "pause_campaign", "campaigns", "Pause an active campaign", "campaign", "paused", reason=True
)
simple_move(
    "apply_credit_note",
    "clients",
    "Apply an issued credit note",
    "credit_note",
    "applied",
    result_fields=("amount",),
)
simple_move(
    "approve_expense",
    "finance",
    "Approve an expense claim",
    "expense_claim",
    "approved",
    param="claim",
    result_fields=("amount",),
)


@action(
    ActionSpec(
        "assign_ticket",
        "interactions",
        "Assign a ticket to an agent",
        "assign_ticket",
        (ref("ticket", "ticket"), ref("agent", "agent")),
    )
)
def assign_ticket(ctx: ActionContext) -> dict[str, Any]:
    ticket = ctx.update("ticket", ctx.param("ticket"), {"agent": ctx.param("agent")})
    if ticket["status"] == "open":
        ticket = ctx.move("ticket", ticket["id"], "assigned")
    return {"ticket": ticket["code"], "status": ticket["status"]}


@action(
    ActionSpec(
        "escalate_ticket",
        "interactions",
        "Escalate a ticket",
        "escalate_ticket",
        (
            ref("ticket", "ticket"),
            ref("raised_by", "agent"),
            count("level", minimum=1, maximum=3),
            text("reason"),
            text("raised_at"),
        ),
    )
)
def escalate_ticket(ctx: ActionContext) -> dict[str, Any]:
    escalation = ctx.create(
        "escalation",
        {
            "ticket": ctx.param("ticket"),
            "raised_by": ctx.param("raised_by"),
            "level": ctx.param("level"),
            "reason": ctx.param("reason"),
            "raised_at": ctx.param("raised_at"),
        },
    )
    return {"escalation": escalation["code"], "level": escalation["level"]}


@action(
    ActionSpec(
        "complete_callback",
        "interactions",
        "Complete a scheduled callback",
        "complete_callback",
        (ref("callback", "callback"),),
    )
)
def complete_callback(ctx: ActionContext) -> dict[str, Any]:
    callback = ctx.record("callback", ctx.param("callback"))
    ctx.update("callback", callback["id"], {"attempts": callback["attempts"] + 1})
    if callback["status"] == "scheduled":
        ctx.move("callback", callback["id"], "due")
    done = ctx.move("callback", callback["id"], "completed")
    return {"callback": done["code"], "attempts": done["attempts"]}


@action(
    ActionSpec(
        "start_campaign",
        "campaigns",
        "Start a draft campaign",
        "start_campaign",
        (ref("campaign", "campaign"),),
    )
)
def start_campaign(ctx: ActionContext) -> dict[str, Any]:
    campaign = ctx.record("campaign", ctx.param("campaign"))
    ready = ctx.tally(
        "SELECT COUNT(*) FROM campaign_list WHERE campaign = ? AND status IN ('ready','in_use')",
        (campaign["id"],),
    )
    ctx.require(ready > 0, "campaign_not_ready", "campaign has no ready list")
    started = ctx.move("campaign", campaign["id"], "active")
    return {"campaign": started["code"], "ready_lists": ready}


@action(
    ActionSpec(
        "record_lead_attempt",
        "campaigns",
        "Record a lead attempt outcome",
        "record_lead_attempt",
        (ref("lead", "lead"), ref("agent", "agent"), text("attempted_at"), text("outcome")),
    )
)
def record_lead_attempt(ctx: ActionContext) -> dict[str, Any]:
    lead = ctx.record("lead", ctx.param("lead"))
    attempt = ctx.create(
        "lead_attempt",
        {
            "lead": lead["id"],
            "agent": ctx.param("agent"),
            "attempted_at": ctx.param("attempted_at"),
            "outcome": ctx.param("outcome"),
        },
    )
    attempts = lead["attempts"] + 1
    ctx.update(
        "lead", lead["id"], {"attempts": attempts, "last_attempt_at": ctx.param("attempted_at")}
    )
    if ctx.param("outcome") == "converted" and lead["status"] in ("new", "queued", "contacted"):
        if lead["status"] == "new":
            ctx.move("lead", lead["id"], "queued")
            ctx.move("lead", lead["id"], "contacted")
        elif lead["status"] == "queued":
            ctx.move("lead", lead["id"], "contacted")
        ctx.move("lead", lead["id"], "converted")
    return {"attempt": attempt["code"], "attempts": attempts}


@action(
    ActionSpec(
        "issue_invoice",
        "clients",
        "Issue a draft invoice",
        "issue_invoice",
        (ref("invoice", "client_invoice"),),
    )
)
def issue_invoice(ctx: ActionContext) -> dict[str, Any]:
    invoice = ctx.record("client_invoice", ctx.param("invoice"))
    lines = ctx.tally(
        "SELECT COALESCE(SUM(amount),0) FROM invoice_line WHERE invoice = ? AND status = 'open'",
        (invoice["id"],),
    )
    ctx.require(
        lines == invoice["subtotal"],
        "invoice_lines_mismatch",
        f"lines total {lines} != subtotal {invoice['subtotal']}",
    )
    issued = ctx.move("client_invoice", invoice["id"], "issued")
    return {"invoice": issued["code"], "total_cents": issued["total"]}


@action(
    ActionSpec(
        "pay_invoice",
        "clients",
        "Mark an invoice paid",
        "pay_invoice",
        (ref("invoice", "client_invoice"), money("amount")),
    )
)
def pay_invoice(ctx: ActionContext) -> dict[str, Any]:
    invoice = ctx.record("client_invoice", ctx.param("invoice"))
    credits = ctx.tally(
        "SELECT COALESCE(SUM(amount),0) FROM credit_note WHERE invoice = ? AND status = 'applied'",
        (invoice["id"],),
    )
    due = invoice["total"] - credits
    ctx.require(
        ctx.param("amount") == due,
        "payment_amount",
        f"amount due is {due} cents after applied credits",
    )
    paid = ctx.move("client_invoice", invoice["id"], "paid")
    return {"invoice": paid["code"], "paid_cents": due}


@action(
    ActionSpec(
        "resolve_finding",
        "compliance",
        "Resolve an audit finding",
        "resolve_finding",
        (ref("finding", "audit_finding"), text("reason")),
    )
)
def resolve_finding(ctx: ActionContext) -> dict[str, Any]:
    finding = ctx.record("audit_finding", ctx.param("finding"))
    if finding["status"] == "open":
        ctx.move("audit_finding", finding["id"], "in_progress")
    done = ctx.move("audit_finding", finding["id"], "resolved", ctx.param("reason"))
    return {"finding": done["code"]}


@action(
    ActionSpec(
        "assign_extension",
        "telephony",
        "Assign an extension to an agent",
        "assign_extension",
        (ref("extension", "extension"), ref("agent", "agent")),
    )
)
def assign_extension(ctx: ActionContext) -> dict[str, Any]:
    extension = ctx.update(
        "extension", ctx.param("extension"), {"agent": ctx.param("agent"), "queue": None}
    )
    if extension["status"] == "available":
        extension = ctx.move("extension", extension["id"], "assigned")
    return {"extension": extension["code"], "number": extension["number"]}


@action(
    ActionSpec(
        "close_ticket",
        "interactions",
        "Resolve and close a ticket",
        "close_ticket",
        (ref("ticket", "ticket"), text("reason")),
    )
)
def close_ticket(ctx: ActionContext) -> dict[str, Any]:
    ticket = ctx.record("ticket", ctx.param("ticket"))
    path = {
        "open": ["assigned", "in_progress", "waiting", "resolved", "closed"],
        "assigned": ["in_progress", "waiting", "resolved", "closed"],
        "in_progress": ["waiting", "resolved", "closed"],
        "waiting": ["resolved", "closed"],
        "resolved": ["closed"],
    }
    steps = path.get(ticket["status"])
    ctx.require(steps is not None, "ticket_closed", "ticket is already closed")
    for step in steps or []:
        ticket = ctx.move("ticket", ticket["id"], step, ctx.param("reason"))
    return {"ticket": ticket["code"], "status": ticket["status"]}


simple_move("activate_client", "clients", "Activate a prospect client", "client", "active")
simple_move("activate_queue", "queues", "Activate a planned queue", "queue", "active")
simple_move("publish_forecast", "workforce", "Publish a draft forecast", "forecast", "published")
simple_move(
    "investigate_complaint",
    "compliance",
    "Start investigating a complaint",
    "complaint",
    "investigating",
)
simple_move("approve_budget", "finance", "Approve a draft budget", "budget", "approved")
simple_move(
    "approve_purchase_order",
    "facilities",
    "Approve a purchase order",
    "purchase_order",
    "approved",
    param="order",
)
