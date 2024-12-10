"""Report declarations: finance depth views.

Second-order finance views: budget owner load, expense category
load, payroll period load, timesheet agent load, bonus reason
load, referral stage load, agent finance depth, and budget period
depth. Money is integer cents.
"""

from callline.reports_engine import report

report(
    "budget_owner_load",
    "finance",
    "Budgets by owner",
    (
        "SELECT owner, COUNT(*) AS budgets, SUM(amount) AS amount_cents, "
        "SUM(status = 'active') AS active, SUM(status = 'approved') AS approved, "
        "MAX(amount) AS max_amount_cents FROM budget GROUP BY owner ORDER BY owner"
    ),
)
report(
    "expense_category_load",
    "finance",
    "Expense claims by category",
    (
        "SELECT category, COUNT(*) AS claims, SUM(amount) AS amount_cents, "
        "SUM(status = 'approved') AS approved, SUM(status = 'paid') AS paid, "
        "COUNT(DISTINCT agent) AS agents FROM expense_claim "
        "GROUP BY category ORDER BY category"
    ),
)
report(
    "payroll_period_load",
    "finance",
    "Payroll runs by period",
    (
        "SELECT period_start, COUNT(*) AS runs, SUM(gross_total) AS gross_cents, "
        "SUM(headcount) AS headcount, SUM(status = 'paid') AS paid, "
        "SUM(gross_total) * 100 / MAX(SUM(headcount), 1) AS gross_per_head_x100 "
        "FROM payroll_run GROUP BY period_start ORDER BY period_start"
    ),
)
report(
    "timesheet_agent_load",
    "finance",
    "Timesheets by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS timesheets, SUM(t.regular_hours) AS regular_hours, "
        "SUM(t.overtime_hours) AS overtime_hours, SUM(t.status = 'approved') AS approved "
        "FROM timesheet t JOIN agent a ON a.id = t.agent GROUP BY a.name ORDER BY a.name"
    ),
    alert=("overtime_hours", 20),
)
report(
    "bonus_reason_load",
    "finance",
    "Bonus awards by reason",
    (
        "SELECT reason, COUNT(*) AS awards, SUM(amount) AS amount_cents, "
        "SUM(status = 'paid') AS paid, COUNT(DISTINCT agent) AS agents "
        "FROM bonus_award GROUP BY reason ORDER BY reason"
    ),
)
report(
    "referral_stage_load",
    "finance",
    "Referrals by status",
    (
        "SELECT status, COUNT(*) AS referrals, SUM(bonus) AS bonus_cents, "
        "COUNT(DISTINCT referrer) AS referrers FROM referral "
        "GROUP BY status ORDER BY status"
    ),
)
report(
    "agent_finance_depth",
    "finance",
    "Finance depth by agent",
    (
        "SELECT a.name AS agent, "
        "(SELECT COALESCE(SUM(amount), 0) FROM expense_claim e WHERE e.agent = a.id) "
        "AS expenses_cents, "
        "(SELECT COALESCE(SUM(amount), 0) FROM bonus_award b WHERE b.agent = a.id) "
        "AS bonuses_cents, "
        "(SELECT COALESCE(SUM(regular_hours + overtime_hours), 0) FROM timesheet t "
        "WHERE t.agent = a.id) AS hours FROM agent a "
        "WHERE EXISTS (SELECT 1 FROM expense_claim e WHERE e.agent = a.id) "
        "OR EXISTS (SELECT 1 FROM bonus_award b WHERE b.agent = a.id) ORDER BY a.name"
    ),
)
report(
    "budget_period_depth",
    "finance",
    "Budgets by period",
    (
        "SELECT period_start, COUNT(*) AS budgets, SUM(amount) AS amount_cents, "
        "COUNT(DISTINCT owner) AS owners, SUM(status = 'closed') AS closed "
        "FROM budget GROUP BY period_start ORDER BY period_start"
    ),
)
