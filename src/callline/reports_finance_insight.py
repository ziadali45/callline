"""Report declarations: finance insight depth.

Second-order finance views: budget owner and period shape, expense
and bonus month profiles, payroll headcount bands, timesheet load,
referral funnels, and per-agent open obligations. Money stays in
integer cents and shares in basis points or x100 units.
"""

from callline.reports_engine import report

report(
    "budget_owner_period_matrix",
    "finance",
    "Budgets by owner and period-start month",
    (
        "SELECT owner, substr(period_start, 1, 7) AS period_month, COUNT(*) AS budgets, "
        "SUM(amount) AS amount_cents, SUM(status = 'draft') AS draft_budgets, "
        "SUM(status = 'approved') AS approved_budgets, "
        "SUM(status = 'active') AS active_budgets, SUM(status = 'closed') AS closed_budgets, "
        "SUM(amount) / COUNT(*) AS avg_amount_cents, MIN(period_start) AS earliest_start, "
        "MAX(period_end) AS latest_end FROM budget GROUP BY owner, period_month "
        "ORDER BY period_month, owner"
    ),
    alert=("draft_budgets", 2),
)

report(
    "expense_category_month_profile",
    "finance",
    "Expense claims by category and incurred month",
    (
        "SELECT category, substr(incurred_on, 1, 7) AS incurred_month, COUNT(*) AS claims, "
        "SUM(amount) AS amount_cents, SUM(status = 'submitted') AS submitted, "
        "SUM(status = 'approved') AS approved, SUM(status = 'rejected') AS rejected, "
        "SUM(status = 'paid') AS paid, SUM(amount) / COUNT(*) AS avg_amount_cents, "
        "COUNT(DISTINCT agent) AS claimants FROM expense_claim "
        "GROUP BY category, incurred_month ORDER BY incurred_month, category"
    ),
    alert=("submitted", 3),
)

report(
    "payroll_headcount_bands",
    "finance",
    "Payroll runs by headcount band",
    (
        "SELECT CASE WHEN headcount < 10 THEN 'under_10' "
        "WHEN headcount < 50 THEN '10_49' WHEN headcount < 200 THEN '50_199' "
        "ELSE '200_plus' END AS headcount_band, COUNT(*) AS runs, "
        "SUM(gross_total) AS gross_cents, SUM(headcount) AS headcount, "
        "SUM(status = 'paid') AS paid_runs, SUM(status = 'approved') AS approved_runs, "
        "SUM(gross_total) / MAX(SUM(headcount), 1) AS gross_per_head_cents "
        "FROM payroll_run GROUP BY headcount_band ORDER BY MIN(headcount)"
    ),
    alert=("approved_runs", 2),
)

report(
    "timesheet_agent_period_load",
    "finance",
    "Timesheet hours by agent and period month",
    (
        "SELECT a.name AS agent, substr(t.period_start, 1, 7) AS period_month, "
        "COUNT(*) AS timesheets, SUM(t.regular_hours) AS regular_hours, "
        "SUM(t.overtime_hours) AS overtime_hours, "
        "SUM(t.regular_hours + t.overtime_hours) AS total_hours, "
        "SUM(t.overtime_hours) * 10000 / MAX(SUM(t.regular_hours + t.overtime_hours), 1) "
        "AS overtime_bp, SUM(t.status IN ('open','submitted')) AS pending, "
        "SUM(t.status = 'approved') AS approved, SUM(t.status = 'paid') AS paid "
        "FROM timesheet t JOIN agent a ON a.id = t.agent "
        "GROUP BY a.name, period_month ORDER BY period_month, a.name"
    ),
    alert=("pending", 2),
)

report(
    "bonus_reason_month_profile",
    "finance",
    "Bonus awards by reason and awarded month",
    (
        "SELECT reason, substr(awarded_on, 1, 7) AS awarded_month, COUNT(*) AS awards, "
        "SUM(amount) AS amount_cents, SUM(status = 'nominated') AS nominated, "
        "SUM(status = 'approved') AS approved, SUM(status = 'paid') AS paid, "
        "SUM(status = 'rejected') AS rejected, SUM(amount) / COUNT(*) AS avg_amount_cents, "
        "COUNT(DISTINCT agent) AS recipients FROM bonus_award "
        "GROUP BY reason, awarded_month ORDER BY awarded_month, reason"
    ),
    alert=("nominated", 2),
)

report(
    "referral_referrer_funnel",
    "finance",
    "Referral funnel and bonus exposure by referrer",
    (
        "SELECT a.name AS referrer, COUNT(*) AS referrals, "
        "SUM(r.status = 'submitted') AS submitted, SUM(r.status = 'screening') AS screening, "
        "SUM(r.status = 'hired') AS hired, SUM(r.status = 'bonus_paid') AS bonus_paid, "
        "SUM(r.status = 'rejected') AS rejected, SUM(r.bonus) AS bonus_cents, "
        "SUM(CASE WHEN r.status = 'hired' THEN r.bonus ELSE 0 END) AS unpaid_bonus_cents, "
        "SUM(r.status IN ('hired','bonus_paid')) * 10000 / COUNT(*) AS hire_bp "
        "FROM referral r JOIN agent a ON a.id = r.referrer "
        "GROUP BY a.name ORDER BY unpaid_bonus_cents DESC, a.name"
    ),
    alert=("submitted", 3),
)

report(
    "budget_period_length_bands",
    "finance",
    "Budgets by period-length band",
    (
        "SELECT CASE WHEN julianday(period_end) - julianday(period_start) < 31 "
        "THEN 'under_month' WHEN julianday(period_end) - julianday(period_start) < 92 "
        "THEN 'quarter' WHEN julianday(period_end) - julianday(period_start) < 366 "
        "THEN 'year' ELSE 'multi_year' END AS length_band, COUNT(*) AS budgets, "
        "SUM(amount) AS amount_cents, SUM(status = 'active') AS active_budgets, "
        "SUM(status = 'closed') AS closed_budgets, "
        "SUM(amount) / COUNT(*) AS avg_amount_cents, COUNT(DISTINCT owner) AS owners "
        "FROM budget GROUP BY length_band "
        "ORDER BY MIN(julianday(period_end) - julianday(period_start))"
    ),
    alert=("active_budgets", 3),
)

report(
    "finance_agent_obligations",
    "finance",
    "Open finance obligations by agent",
    (
        "SELECT a.name AS agent, "
        "(SELECT COUNT(*) FROM expense_claim e WHERE e.agent = a.id "
        "AND e.status IN ('submitted','approved')) AS open_expenses, "
        "(SELECT COALESCE(SUM(e.amount), 0) FROM expense_claim e WHERE e.agent = a.id "
        "AND e.status IN ('submitted','approved')) AS open_expense_cents, "
        "(SELECT COUNT(*) FROM bonus_award b WHERE b.agent = a.id "
        "AND b.status IN ('nominated','approved')) AS unpaid_bonuses, "
        "(SELECT COALESCE(SUM(b.amount), 0) FROM bonus_award b WHERE b.agent = a.id "
        "AND b.status IN ('nominated','approved')) AS unpaid_bonus_cents, "
        "(SELECT COALESCE(SUM(r.bonus), 0) FROM referral r WHERE r.referrer = a.id "
        "AND r.status = 'hired') AS unpaid_referral_cents, "
        "(SELECT COALESCE(SUM(t.overtime_hours), 0) FROM timesheet t WHERE t.agent = a.id "
        "AND t.status IN ('open','submitted','approved')) AS unpaid_overtime_hours "
        "FROM agent a WHERE EXISTS (SELECT 1 FROM expense_claim e WHERE e.agent = a.id) "
        "OR EXISTS (SELECT 1 FROM bonus_award b WHERE b.agent = a.id) "
        "OR EXISTS (SELECT 1 FROM referral r WHERE r.referrer = a.id) "
        "OR EXISTS (SELECT 1 FROM timesheet t WHERE t.agent = a.id) "
        "ORDER BY open_expense_cents + unpaid_bonus_cents DESC, a.name"
    ),
    alert=("open_expenses", 3),
)
