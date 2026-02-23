"""Finance review reports: budget burn, payroll, agent earnings.

Money stays integer cents. Budget burn compares approved expense
claims inside each budget period with the declared budget amount.
"""

from callline.reports_engine import report

report(
    "budget_burn_review",
    "finance",
    "Approved expense burn against each budget",
    (
        "SELECT b.code AS budget, b.name AS name, b.status AS status, b.amount AS "
        "amount, b.owner AS owner, (SELECT COALESCE(SUM(e.amount), 0) FROM "
        "expense_claim e WHERE e.incurred_on BETWEEN b.period_start AND b.period_end "
        "AND e.status IN ('approved','paid')) AS approved_spend, (SELECT "
        "COALESCE(SUM(e.amount), 0) FROM expense_claim e WHERE e.incurred_on BETWEEN "
        "b.period_start AND b.period_end AND e.status IN ('approved','paid')) * 10000 "
        "/ MAX(b.amount, 1) AS burn_bp, b.amount - (SELECT COALESCE(SUM(e.amount), 0) "
        "FROM expense_claim e WHERE e.incurred_on BETWEEN b.period_start AND "
        "b.period_end AND e.status IN ('approved','paid')) AS remaining FROM budget b "
        "ORDER BY b.code"
    ),
    alert=("burn_bp", 9000),
)

report(
    "expense_category_review",
    "finance",
    "Expense claims by category and status",
    (
        "SELECT category, status, COUNT(*) AS claims, SUM(amount) AS amount, "
        "COUNT(DISTINCT agent) AS agents, MAX(amount) AS largest_claim FROM "
        "expense_claim GROUP BY category, status ORDER BY category, status"
    ),
)

report(
    "payroll_run_review",
    "finance",
    "Payroll runs with per-head gross",
    (
        "SELECT code, status, period_start, period_end, gross_total, headcount, "
        "gross_total / MAX(headcount, 1) AS gross_per_head FROM payroll_run ORDER BY "
        "period_start, code"
    ),
)

report(
    "timesheet_agent_review",
    "finance",
    "Timesheet hours per agent",
    (
        "SELECT a.code AS agent, COUNT(t.id) AS timesheets, SUM(t.regular_hours) AS "
        "regular_hours, SUM(t.overtime_hours) AS overtime_hours, SUM(t.regular_hours "
        "+ t.overtime_hours) AS total_hours, SUM(t.status = 'paid') AS paid_sheets "
        "FROM agent a JOIN timesheet t ON t.agent = a.id GROUP BY a.id ORDER BY "
        "a.code"
    ),
)

report(
    "bonus_award_review",
    "finance",
    "Bonus awards by status",
    (
        "SELECT status, COUNT(*) AS awards, SUM(amount) AS amount, COUNT(DISTINCT "
        "agent) AS agents, MAX(amount) AS largest_award, MIN(awarded_on) AS "
        "first_awarded FROM bonus_award GROUP BY status ORDER BY status"
    ),
)

report(
    "referral_funnel_review",
    "finance",
    "Referral funnel by status",
    (
        "SELECT status, COUNT(*) AS referrals, SUM(bonus) AS bonus_total, "
        "COUNT(DISTINCT referrer) AS referrers, SUM(status = 'bonus_paid') AS "
        "bonuses_paid FROM referral GROUP BY status ORDER BY status"
    ),
)

report(
    "agent_earnings_review",
    "finance",
    "Agent earnings across expenses bonuses and referrals",
    (
        "SELECT a.code AS agent, a.name AS name, (SELECT COALESCE(SUM(e.amount), 0) "
        "FROM expense_claim e WHERE e.agent = a.id AND e.status = 'paid') AS "
        "expenses_paid, (SELECT COALESCE(SUM(b.amount), 0) FROM bonus_award b WHERE "
        "b.agent = a.id AND b.status = 'paid') AS bonuses_paid, (SELECT "
        "COALESCE(SUM(r.bonus), 0) FROM referral r WHERE r.referrer = a.id AND "
        "r.status = 'bonus_paid') AS referral_bonuses, (SELECT "
        "COALESCE(SUM(e.amount), 0) FROM expense_claim e WHERE e.agent = a.id AND "
        "e.status = 'paid') + (SELECT COALESCE(SUM(b.amount), 0) FROM bonus_award b "
        "WHERE b.agent = a.id AND b.status = 'paid') + (SELECT COALESCE(SUM(r.bonus), "
        "0) FROM referral r WHERE r.referrer = a.id AND r.status = 'bonus_paid') AS "
        "total_paid FROM agent a WHERE a.status = 'active' ORDER BY total_paid DESC, "
        "a.code"
    ),
)

report(
    "budget_owner_review",
    "finance",
    "Budgets by owner",
    (
        "SELECT owner, COUNT(*) AS budgets, SUM(status = 'active') AS active_budgets, "
        "SUM(amount) AS amount, MIN(period_start) AS first_period, MAX(period_end) AS "
        "last_period FROM budget GROUP BY owner ORDER BY owner"
    ),
)
