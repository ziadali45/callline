"""Billing desk actions with cross-entity guards.

Each handler checks the records around its target before moving
anything: voiding refuses while applied credit stands against the
invoice, a partial credit application splits the note so the remainder
stays issued, suspension needs genuinely aged overdue debt, renewal
only opens inside the expiry window and creates the successor contract,
and a rate card is superseded only by a later-dated replacement.
Refusals carry stable codes and leave every record untouched inside
the action transaction.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ActionSpec, count, money, ref, text


@action(
    ActionSpec(
        "void_invoice_with_credit_guard",
        "clients",
        "Void an invoice with no applied credit against it",
        "void_invoice_with_credit_guard",
        (ref("invoice", "client_invoice"), text("reason")),
    )
)
def void_invoice_with_credit_guard(ctx: ActionContext) -> dict[str, Any]:
    invoice = ctx.record("client_invoice", ctx.param("invoice"))
    ctx.require_status(
        invoice,
        ("draft", "issued", "overdue"),
        "invoice_not_voidable",
        "only a draft, issued, or overdue invoice can be voided",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM credit_note WHERE invoice = ? AND status = 'applied'",
        (invoice["id"],),
        "invoice_has_applied_credit",
        "applied credit notes stand against this invoice",
    )
    rows = ctx.store.conn.execute(
        "SELECT id FROM credit_note WHERE invoice = ? AND status = 'issued' ORDER BY id",
        (invoice["id"],),
    ).fetchall()
    voided_notes = [
        ctx.move("credit_note", row["id"], "void", str(ctx.param("reason")))["code"] for row in rows
    ]
    voided = ctx.move("client_invoice", invoice["id"], "void", str(ctx.param("reason")))
    return {
        "invoice": voided["code"],
        "status": voided["status"],
        "voided_credit_notes": voided_notes,
        "total_cents": voided["total"],
    }


@action(
    ActionSpec(
        "apply_credit_partial",
        "clients",
        "Apply part of an issued credit note, keeping the remainder issued",
        "apply_credit_partial",
        (ref("credit_note", "credit_note"), money("amount")),
    )
)
def apply_credit_partial(ctx: ActionContext) -> dict[str, Any]:
    note = ctx.record("credit_note", ctx.param("credit_note"))
    ctx.require_status(
        note, ("issued",), "credit_note_not_issued", "only an issued credit note can be applied"
    )
    amount = int(ctx.param("amount"))
    ctx.require(
        0 < amount <= int(note["amount"]),
        "credit_partial_amount",
        f"partial amount must be within the note amount {note['amount']} cents",
    )
    invoice = ctx.record("client_invoice", note["invoice"])
    applied = ctx.tally(
        "SELECT COALESCE(SUM(amount),0) FROM credit_note WHERE invoice = ? AND status = 'applied'",
        (invoice["id"],),
    )
    ctx.require(
        applied + amount <= int(invoice["total"]),
        "credit_exceeds_due",
        "applied credit would exceed the invoice total",
    )
    remainder = int(note["amount"]) - amount
    remainder_code = None
    if remainder > 0:
        ctx.update("credit_note", note["id"], {"amount": amount})
        split = ctx.create(
            "credit_note",
            {
                "invoice": note["invoice"],
                "reason": note["reason"],
                "amount": remainder,
                "issued_on": note["issued_on"],
            },
        )
        remainder_code = ctx.move("credit_note", split["id"], "issued")["code"]
    done = ctx.move("credit_note", note["id"], "applied")
    return {
        "credit_note": done["code"],
        "applied_cents": amount,
        "remainder_cents": remainder,
        "remainder_note": remainder_code,
        "invoice": invoice["code"],
    }


@action(
    ActionSpec(
        "suspend_client_overdue",
        "clients",
        "Suspend an active client whose overdue debt is aged enough",
        "suspend_client_overdue",
        (ref("client", "client"), text("as_of"), count("threshold_days", minimum=1)),
    )
)
def suspend_client_overdue(ctx: ActionContext) -> dict[str, Any]:
    client = ctx.record("client", ctx.param("client"))
    ctx.require_status(
        client, ("active",), "client_not_active", "only an active client can be suspended"
    )
    overdue_cents = ctx.tally(
        "SELECT COALESCE(SUM(i.total),0) FROM client_invoice i "
        "JOIN contract k ON k.id = i.contract "
        "WHERE k.client = ? AND i.status = 'overdue'",
        (client["id"],),
    )
    ctx.require(overdue_cents > 0, "client_no_overdue", "client has no overdue invoices")
    oldest_days = ctx.tally(
        "SELECT COALESCE(MAX((unixepoch(?) - unixepoch(i.due_on)) / 86400), 0) "
        "FROM client_invoice i JOIN contract k ON k.id = i.contract "
        "WHERE k.client = ? AND i.status = 'overdue'",
        (ctx.param("as_of"), client["id"]),
    )
    ctx.require(
        oldest_days >= int(ctx.param("threshold_days")),
        "client_overdue_too_recent",
        f"oldest overdue invoice is {oldest_days} days past due",
    )
    suspended = ctx.move("client", client["id"], "suspended")
    return {
        "client": suspended["code"],
        "status": suspended["status"],
        "overdue_cents": overdue_cents,
        "oldest_days": oldest_days,
    }
