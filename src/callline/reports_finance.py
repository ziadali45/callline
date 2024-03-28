"""Report declarations: finance."""

from callline.reports_engine import report

report(
    "budgets_by_status",
    "finance",
    "Budgets by status",
    (
        "SELECT status, COUNT(*) AS budgets, SUM(amount) AS amount_cents FROM "
        "budget GROUP BY status ORDER BY status "
    ),
)

report(
    "expenses_by_category",
    "finance",
    "Approved expenses by category",
    (
        "SELECT category, COUNT(*) AS claims, SUM(amount) AS amount_cents FROM "
        "expense_claim WHERE status IN ('approved','paid') GROUP BY category ORDER "
        "BY amount_cents DESC "
    ),
)

report(
    "payroll_totals",
    "finance",
    "Payroll runs by status",
    (
        "SELECT status, COUNT(*) AS runs, SUM(gross_total) AS gross_cents, "
        "SUM(headcount) AS headcount FROM payroll_run GROUP BY status ORDER BY "
        "status "
    ),
)

report(
    "timesheet_hours_by_agent",
    "finance",
    "Timesheet hours by agent",
    (
        "SELECT a.name AS agent, SUM(t.regular_hours) AS regular, "
        "SUM(t.overtime_hours) AS overtime FROM timesheet t JOIN agent a ON a.id = "
        "t.agent WHERE t.status IN ('approved','paid') GROUP BY a.name ORDER BY "
        "overtime DESC "
    ),
    alert=("overtime", 40),
)

report(
    "bonuses_by_agent",
    "finance",
    "Bonuses by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS awards, SUM(b.amount) AS amount_cents "
        "FROM bonus_award b JOIN agent a ON a.id = b.agent WHERE b.status IN "
        "('approved','paid') GROUP BY a.name ORDER BY amount_cents DESC "
    ),
)

report(
    "referral_funnel",
    "finance",
    "Referrals by status",
    (
        "SELECT status, COUNT(*) AS referrals, SUM(bonus) AS bonus_cents FROM "
        "referral GROUP BY status ORDER BY referrals DESC "
    ),
)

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

report(
    "payroll_by_period",
    "finance",
    "Payroll totals by period",
    (
        "SELECT period_start, COUNT(*) AS runs, SUM(gross_total) AS gross_cents, "
        "SUM(headcount) AS headcount FROM payroll_run GROUP BY period_start ORDER "
        "BY period_start "
    ),
)

report(
    "budgets_by_owner",
    "finance",
    "Budget allocation by owner",
    (
        "SELECT owner, COUNT(*) AS budgets, SUM(amount) AS amount_cents FROM budget "
        "WHERE status IN ('approved','active') GROUP BY owner ORDER BY amount_cents "
        "DESC "
    ),
)
