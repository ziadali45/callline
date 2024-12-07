"""Report declarations: finance."""

from callline.reports_engine import report

report(
    "expense_claims_pending",
    "finance",
    "Pending expense claims",
    (
        "SELECT e.code, a.name AS agent, e.category, e.amount AS amount_cents, "
        "e.incurred_on FROM expense_claim e JOIN agent a ON a.id = e.agent WHERE "
        "e.status = 'submitted' ORDER BY e.incurred_on "
    ),
    alert=("amount_cents", 0),
)

report(
    "budget_window",
    "finance",
    "Budgets covering a date",
    (
        "SELECT name, amount AS amount_cents, owner FROM budget WHERE status IN "
        "('approved','active') AND period_start <= :on_date AND period_end >= "
        ":on_date ORDER BY amount_cents DESC "
    ),
)

