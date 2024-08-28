"""Finance-desk actions: stable-code refusals before any write.

Each guard checks its record's status, dates, and amounts (integer
cents) and refuses with a stable code before moving anything, so a
refused action leaves the ledger exactly as it found it.
"""

from __future__ import annotations

from datetime import date
from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text

_EXPENSE_CAP_CENTS = 100000
_EXPENSE_MAX_AGE_DAYS = 90


def _reason(ctx: ActionContext, code: str, message: str) -> str:
    reason = str(ctx.param("reason")).strip()
    ctx.require(len(reason) >= 8, code, message)
    return reason


def _age_days(as_of: str, on: object) -> int:
    return (date.fromisoformat(as_of) - date.fromisoformat(str(on))).days


@action(
    "approve_expense_guard",
    "finance",
    "Approve a submitted expense claim within cap and age limits",
    ref("claim", "expense_claim"),
    text("as_of"),
    text("reason"),
)
def approve_expense_guard(ctx: ActionContext) -> dict[str, Any]:
    claim = ctx.record("expense_claim", ctx.param("claim"))
    reason = _reason(ctx, "expense_reason_short", "approval reason is too short")
    ctx.require_status(claim, ("submitted",), "expense_not_submitted", "claim is not submitted")
    ctx.require(
        int(claim["amount"]) <= _EXPENSE_CAP_CENTS,
        "expense_over_approval_cap",
        "claim exceeds the desk approval cap",
    )
    age = _age_days(str(ctx.param("as_of")), claim["incurred_on"])
    ctx.require(age >= 0, "expense_incurred_in_future", "claim was incurred after the as-of date")
    ctx.require(
        age <= _EXPENSE_MAX_AGE_DAYS,
        "expense_too_old_to_approve",
        "claim is too old to approve at the desk",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM expense_claim WHERE id != ? AND agent = ? AND category = ? "
        "AND amount = ? AND incurred_on = ? AND status IN ('approved','paid')",
        (claim["id"], claim["agent"], claim["category"], claim["amount"], claim["incurred_on"]),
        "expense_duplicate_approved",
        "an identical claim is already approved",
    )
    done = ctx.move("expense_claim", claim["id"], "approved", reason)
    return {
        "claim": done["code"],
        "agent": ctx.record("agent", claim["agent"])["name"],
        "category": done["category"],
        "amount_cents": done["amount"],
        "status": done["status"],
        "age_days": age,
    }


@action(
    "pay_bonus_guard",
    "finance",
    "Pay an approved bonus award once",
    ref("award", "bonus_award"),
    text("as_of"),
    text("reason"),
)
def pay_bonus_guard(ctx: ActionContext) -> dict[str, Any]:
    award = ctx.record("bonus_award", ctx.param("award"))
    reason = _reason(ctx, "bonus_reason_short", "payment reason is too short")
    ctx.require_status(award, ("approved",), "bonus_not_approved", "bonus is not approved")
    ctx.require(int(award["amount"]) > 0, "bonus_amount_zero", "bonus amount is zero")
    age = _age_days(str(ctx.param("as_of")), award["awarded_on"])
    ctx.require(age >= 0, "bonus_awarded_in_future", "bonus was awarded after the as-of date")
    ctx.require_zero(
        "SELECT COUNT(*) FROM bonus_award WHERE id != ? AND agent = ? AND reason = ? "
        "AND amount = ? AND status = 'paid'",
        (award["id"], award["agent"], award["reason"], award["amount"]),
        "bonus_duplicate_paid",
        "an identical bonus is already paid",
    )
    done = ctx.move("bonus_award", award["id"], "paid", reason)
    return {
        "award": done["code"],
        "agent": ctx.record("agent", award["agent"])["name"],
        "reason": done["reason"],
        "amount_cents": done["amount"],
        "status": done["status"],
        "days_since_award": age,
    }


@action(
    "close_budget_guard",
    "finance",
    "Close an active budget once its period ends",
    ref("budget", "budget"),
    text("as_of"),
    text("reason"),
)
def close_budget_guard(ctx: ActionContext) -> dict[str, Any]:
    budget = ctx.record("budget", ctx.param("budget"))
    reason = _reason(ctx, "budget_reason_short", "closure reason is too short")
    ctx.require_status(budget, ("active",), "budget_not_active", "only an active budget closes")
    as_of = str(ctx.param("as_of"))
    ctx.require(as_of >= str(budget["period_start"]), "budget_not_started", "budget not started")
    ctx.require(as_of >= str(budget["period_end"]), "budget_period_open", "budget period is open")
    ctx.require_zero(
        "SELECT COUNT(*) FROM expense_claim WHERE status = 'submitted' "
        "AND incurred_on BETWEEN ? AND ?",
        (budget["period_start"], budget["period_end"]),
        "budget_has_pending_expenses",
        "submitted expenses fall inside the budget window",
    )
    done = ctx.move("budget", budget["id"], "closed", reason)
    return {
        "budget": done["code"],
        "name": done["name"],
        "owner": done["owner"],
        "amount_cents": done["amount"],
        "status": done["status"],
        "window_days": _age_days(str(budget["period_end"]), budget["period_start"]) + 1,
        "days_since_end": _age_days(as_of, budget["period_end"]),
    }
