"""Finance insight actions with cross-entity guards.

Budget activation stays inside its period with no overlapping active
budget for the owner, expense rejection follows the incurred date,
timesheet approval waits for the period to end, and referral screening
checks the candidate is not the referrer. Refusals write nothing.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import date_f, ref, text


@action(
    "activate_budget_guard",
    "finance",
    "Activate an approved budget inside its period",
    ref("budget", "budget"),
    date_f("as_of"),
    text("reason"),
)
def activate_budget_guard(ctx: ActionContext) -> dict[str, Any]:
    budget = ctx.record("budget", ctx.param("budget"))
    reason = ctx.reason("budget_reason_short", "activation reason is too short")
    ctx.require_status(
        budget, ("approved",), "budget_not_approved", "only an approved budget activates"
    )
    as_of = str(ctx.param("as_of"))
    ctx.guards(
        (as_of >= str(budget["period_start"]), "budget_not_started", "budget period not started"),
        (as_of <= str(budget["period_end"]), "budget_period_ended", "budget period has ended"),
        (int(budget["amount"]) > 0, "budget_amount_zero", "budget amount is zero"),
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM budget WHERE id != ? AND owner = ? AND status = 'active' "
        "AND period_start <= ? AND ? <= period_end",
        (budget["id"], budget["owner"], budget["period_end"], budget["period_start"]),
        "budget_owner_overlap",
        "owner already has an overlapping active budget",
    )
    done = ctx.move("budget", budget["id"], "active", reason)
    return ctx.result_of(
        done,
        "budget",
        "name",
        "owner",
        "status",
        amount_cents=done["amount"],
        days_remaining=ctx.age_days(str(budget["period_end"]), as_of),
    )


@action(
    "reject_expense_guard",
    "finance",
    "Reject an open expense claim with a stated basis",
    ref("claim", "expense_claim"),
    date_f("decided_on"),
    text("reason"),
)
def reject_expense_guard(ctx: ActionContext) -> dict[str, Any]:
    claim = ctx.record("expense_claim", ctx.param("claim"))
    reason = ctx.reason("expense_reason_short", "rejection reason is too short")
    ctx.require_status(
        claim,
        ("submitted", "approved"),
        "expense_not_open",
        "only a submitted or approved claim can be rejected",
    )
    age = ctx.age_days(ctx.param("decided_on"), claim["incurred_on"])
    ctx.guards(
        (age >= 0, "expense_decided_before_incurred", "decision predates the expense"),
        (int(claim["amount"]) > 0, "expense_amount_zero", "claim amount is zero"),
    )
    agent = ctx.record("agent", claim["agent"])
    done = ctx.move_through("expense_claim", claim, "approved", "rejected", reason)
    return ctx.result_of(
        done,
        "claim",
        "category",
        "status",
        agent=agent["name"],
        amount_cents=done["amount"],
        age_days=age,
    )


@action(
    "approve_timesheet_guard",
    "finance",
    "Approve a submitted timesheet after its period ends",
    ref("timesheet", "timesheet"),
    date_f("as_of"),
    text("reason"),
)
def approve_timesheet_guard(ctx: ActionContext) -> dict[str, Any]:
    sheet = ctx.record("timesheet", ctx.param("timesheet"))
    reason = ctx.reason("timesheet_reason_short", "approval reason is too short")
    ctx.require_status(
        sheet, ("submitted",), "timesheet_not_submitted", "only a submitted timesheet approves"
    )
    as_of = str(ctx.param("as_of"))
    total = int(sheet["regular_hours"]) + int(sheet["overtime_hours"])
    ctx.guards(
        (as_of >= str(sheet["period_end"]), "timesheet_period_open", "timesheet period is open"),
        (total > 0, "timesheet_hours_zero", "timesheet has no hours"),
        (
            int(sheet["overtime_hours"]) <= int(sheet["regular_hours"]),
            "timesheet_overtime_excess",
            "overtime exceeds regular hours",
        ),
    )
    agent = ctx.record("agent", sheet["agent"])
    done = ctx.move("timesheet", sheet["id"], "approved", reason)
    return ctx.result_of(
        done,
        "timesheet",
        "status",
        agent=agent["name"],
        regular_hours=done["regular_hours"],
        overtime_hours=done["overtime_hours"],
        total_hours=total,
    )


@action(
    "screen_referral_guard",
    "finance",
    "Move a submitted referral into screening",
    ref("referral", "referral"),
    text("reason"),
)
def screen_referral_guard(ctx: ActionContext) -> dict[str, Any]:
    referral = ctx.record("referral", ctx.param("referral"))
    reason = ctx.reason("referral_reason_short", "screening reason is too short")
    ctx.require_status(
        referral, ("submitted",), "referral_not_submitted", "only a submitted referral screens"
    )
    referrer = ctx.record("agent", referral["referrer"])
    email = str(referral["candidate_email"]).strip().lower()
    ctx.guards(
        ("@" in email, "referral_email_invalid", "candidate email has no at sign"),
        (
            email != str(referrer["email"]).strip().lower(),
            "referral_self_referral",
            "candidate email matches the referrer",
        ),
        (int(referral["bonus"]) > 0, "referral_bonus_zero", "referral bonus is zero"),
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM referral WHERE id != ? AND lower(candidate_email) = ? "
        "AND status IN ('screening','hired','bonus_paid')",
        (referral["id"], email),
        "referral_candidate_active",
        "candidate already has an active referral",
    )
    done = ctx.move("referral", referral["id"], "screening", reason)
    return ctx.result_of(
        done,
        "referral",
        "candidate_name",
        "status",
        referrer=referrer["name"],
        bonus_cents=done["bonus"],
    )
