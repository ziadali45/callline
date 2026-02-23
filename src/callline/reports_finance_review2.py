"""Finance second review reports: owner, category, and payroll views.

Money stays integer cents; overtime share is basis points of total
timesheet hours with multiplication before division.
"""

from callline.reports_engine import report

report(
    "budget_period_value_review",
    "finance",
    "Budgets by period start",
    (
        "SELECT period_start, COUNT(*) AS budgets, SUM(amount) AS amount, SUM(status "
        "= 'active') AS active, COUNT(DISTINCT owner) AS owners FROM budget GROUP BY "
        "period_start ORDER BY period_start"
    ),
)

report(
    "expense_agent_category_review",
    "finance",
    "Expense claims per agent and category",
    (
        "SELECT a.code AS agent, e.category AS category, COUNT(*) AS claims, "
        "SUM(e.amount) AS amount, SUM(e.status = 'paid') AS paid FROM expense_claim e "
        "JOIN agent a ON a.id = e.agent GROUP BY a.id, e.category ORDER BY amount "
        "DESC, a.code, e.category"
    ),
)

report(
    "payroll_status_value_review",
    "finance",
    "Payroll value by status",
    (
        "SELECT status, COUNT(*) AS runs, SUM(gross_total) AS gross_total, "
        "SUM(headcount) AS headcount, SUM(gross_total) / MAX(SUM(headcount), 1) AS "
        "gross_per_head FROM payroll_run GROUP BY status ORDER BY status"
    ),
)

report(
    "timesheet_overtime_share_review",
    "finance",
    "Overtime share per agent",
    (
        "SELECT a.code AS agent, COUNT(t.id) AS timesheets, SUM(t.regular_hours) AS "
        "regular_hours, SUM(t.overtime_hours) AS overtime_hours, "
        "SUM(t.overtime_hours) * 10000 / MAX(SUM(t.regular_hours + t.overtime_hours), "
        "1) AS overtime_bp FROM agent a JOIN timesheet t ON t.agent = a.id GROUP BY "
        "a.id ORDER BY overtime_bp DESC, a.code"
    ),
    alert=("overtime_bp", 1000),
)

report(
    "bonus_reason_value_review",
    "finance",
    "Bonus value by reason",
    (
        "SELECT reason, COUNT(*) AS awards, SUM(amount) AS amount, SUM(status = "
        "'paid') AS paid, COUNT(DISTINCT agent) AS agents FROM bonus_award GROUP BY "
        "reason ORDER BY amount DESC, reason"
    ),
)

report(
    "referral_referrer_value_review",
    "finance",
    "Referral bonuses per referrer",
    (
        "SELECT a.code AS referrer, COUNT(r.id) AS referrals, SUM(r.bonus) AS "
        "bonus_total, SUM(r.status = 'bonus_paid') AS bonuses_paid, SUM(r.status = "
        "'hired') AS hired FROM agent a JOIN referral r ON r.referrer = a.id GROUP BY "
        "a.id ORDER BY bonus_total DESC, a.code"
    ),
)
