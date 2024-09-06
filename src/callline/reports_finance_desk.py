"""Finance-desk reports: budgets, expenses, and payroll runs.

Money stays integer cents end to end; ratios are integer basis points
(multiplication before division) and ages are whole days from
``unixepoch`` differences divided by 86400, with ``:as_of`` supplied by
the caller. Live budgets are approved or active ones.
"""

from callline.reports_engine import report

report(
    "budget_expiry_risk",
    "finance",
    "Live budgets by time left in their window",
    (
        "WITH live AS (SELECT code, name, owner, status, amount AS amount_cents, "
        "(unixepoch(period_end) - unixepoch(period_start)) / 86400 + 1 AS window_days, "
        "MIN(MAX((unixepoch(:as_of) - unixepoch(period_start)) / 86400 + 1, 0), "
        "(unixepoch(period_end) - unixepoch(period_start)) / 86400 + 1) AS days_elapsed, "
        "(unixepoch(period_end) - unixepoch(:as_of)) / 86400 AS days_remaining, "
        "MAX((unixepoch(:as_of) - unixepoch(period_end)) / 86400, 0) AS overdue_days "
        "FROM budget WHERE status IN ('approved','active')) SELECT code, name, owner, "
        "status, amount_cents, window_days, days_elapsed, days_remaining, overdue_days, "
        "days_elapsed * 10000 / window_days AS elapsed_bp FROM live "
        "ORDER BY days_remaining, name"
    ),
    alert=("overdue_days", 0),
)

report(
    "budget_owner_concentration",
    "finance",
    "Budget concentration by owner",
    (
        "WITH per_owner AS (SELECT owner, COUNT(*) AS budgets, SUM(CASE WHEN status IN "
        "('approved','active') THEN amount ELSE 0 END) AS live_cents, SUM(CASE WHEN "
        "status = 'draft' THEN amount ELSE 0 END) AS draft_cents, SUM(CASE WHEN status "
        "= 'closed' THEN amount ELSE 0 END) AS closed_cents, MAX(CASE WHEN status IN "
        "('approved','active') THEN amount ELSE 0 END) AS largest_live_cents FROM budget "
        "GROUP BY owner) SELECT owner, budgets, live_cents, draft_cents, closed_cents, "
        "largest_live_cents, live_cents * 10000 / MAX((SELECT SUM(amount) FROM budget "
        "WHERE status IN ('approved','active')), 1) AS live_share_bp FROM per_owner "
        "ORDER BY live_cents DESC, owner"
    ),
    alert=("live_share_bp", 5000),
)

report(
    "budget_period_overlap",
    "finance",
    "Overlapping live budgets held by one owner",
    (
        "SELECT a.owner AS owner, a.name AS first_budget, b.name AS second_budget, "
        "(MIN(unixepoch(a.period_end), unixepoch(b.period_end)) - "
        "MAX(unixepoch(a.period_start), unixepoch(b.period_start))) / 86400 + 1 AS "
        "overlap_days, a.amount + b.amount AS combined_cents FROM budget a JOIN budget b "
        "ON b.id > a.id AND b.owner = a.owner AND a.status IN ('approved','active') AND "
        "b.status IN ('approved','active') AND a.period_start <= b.period_end AND "
        "b.period_start <= a.period_end ORDER BY overlap_days DESC, owner, first_budget"
    ),
    alert=("overlap_days", 14),
)

report(
    "expense_ageing_bands",
    "finance",
    "Submitted expense claims by age band",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('0-7', -100000, 7), ('8-30', 8, 30), "
        "('31-60', 31, 60), ('61+', 61, 100000)) SELECT b.band AS band, COUNT(e.id) AS "
        "claims, COALESCE(SUM(e.amount), 0) AS amount_cents, COALESCE(MAX(e.amount), 0) "
        "AS largest_cents, COUNT(e.id) * 10000 / MAX((SELECT COUNT(*) FROM expense_claim "
        "WHERE status = 'submitted'), 1) AS share_bp, COALESCE(SUM((unixepoch(:as_of) - "
        "unixepoch(e.incurred_on)) / 86400) * 10 / COUNT(e.id), 0) AS avg_age_days_x10 "
        "FROM bands b LEFT JOIN expense_claim e ON e.status = 'submitted' AND "
        "(unixepoch(:as_of) - unixepoch(e.incurred_on)) / 86400 BETWEEN b.lo AND b.hi "
        "GROUP BY b.band, b.lo ORDER BY b.lo"
    ),
    alert=("amount_cents", 40000),
)

report(
    "expense_decision_rate_by_category",
    "finance",
    "Expense decision rate by category",
    (
        "SELECT category, COUNT(*) AS claims, SUM(status = 'submitted') AS submitted, "
        "SUM(status = 'approved') AS approved, SUM(status = 'paid') AS paid, "
        "SUM(status = 'rejected') AS rejected, SUM(status != 'submitted') AS decided, "
        "SUM(status IN ('approved','paid')) * 10000 / MAX(SUM(status != 'submitted'), 1) "
        "AS approval_bp, SUM(amount) AS amount_cents, SUM(CASE WHEN status IN "
        "('approved','paid') THEN amount ELSE 0 END) AS approved_cents, SUM(amount) / "
        "COUNT(*) AS avg_claim_cents FROM expense_claim GROUP BY category "
        "ORDER BY approval_bp DESC, category"
    ),
    alert=("rejected", 0),
)

report(
    "expense_claimant_load",
    "finance",
    "Expense load by claimant",
    (
        "SELECT a.name AS agent, COUNT(*) AS claims, SUM(CASE WHEN e.status = 'submitted' "
        "THEN e.amount ELSE 0 END) AS submitted_cents, SUM(CASE WHEN e.status IN "
        "('approved','paid') THEN e.amount ELSE 0 END) AS approved_cents, SUM(CASE WHEN "
        "e.status = 'rejected' THEN e.amount ELSE 0 END) AS rejected_cents, SUM(e.amount) "
        "AS total_cents, MAX(e.amount) AS largest_cents, SUM(e.status = 'submitted') * "
        "10000 / COUNT(*) AS submitted_share_bp FROM expense_claim e JOIN agent a ON "
        "a.id = e.agent GROUP BY a.id, a.name ORDER BY submitted_cents DESC, agent"
    ),
    alert=("submitted_cents", 50000),
)

report(
    "expense_incurred_month_profile",
    "finance",
    "Expense profile by incurred month",
    (
        "SELECT substr(incurred_on, 1, 7) AS month, COUNT(*) AS claims, "
        "SUM(status = 'submitted') AS submitted, SUM(status IN ('approved','paid')) AS "
        "approved_or_paid, SUM(status = 'rejected') AS rejected, SUM(amount) AS "
        "amount_cents, SUM(CASE WHEN status IN ('approved','paid') THEN amount ELSE 0 "
        "END) AS approved_cents, SUM(status IN ('approved','paid')) * 10000 / "
        "MAX(SUM(status != 'submitted'), 1) AS approval_bp FROM expense_claim "
        "GROUP BY month ORDER BY month"
    ),
    alert=("rejected", 0),
)

report(
    "payroll_cost_per_head",
    "finance",
    "Payroll cost per head by run",
    (
        "SELECT period_start, period_end, status, COUNT(*) AS runs, SUM(gross_total) AS "
        "gross_cents, SUM(headcount) AS headcount, SUM(gross_total) / MAX(SUM(headcount), "
        "1) AS per_head_cents, (unixepoch(period_end) - unixepoch(period_start)) / 86400 "
        "+ 1 AS period_days, SUM(gross_total) / ((unixepoch(period_end) - "
        "unixepoch(period_start)) / 86400 + 1) AS daily_gross_cents FROM payroll_run "
        "GROUP BY period_start, period_end, status ORDER BY period_start, status"
    ),
    alert=("per_head_cents", 95000),
)

report(
    "payroll_period_growth",
    "finance",
    "Approved payroll growth by period",
    (
        "WITH periods AS (SELECT period_start, COUNT(*) AS runs, SUM(gross_total) AS "
        "gross_cents, SUM(headcount) AS headcount FROM payroll_run WHERE status IN "
        "('approved','paid') GROUP BY period_start), sequenced AS (SELECT period_start, "
        "runs, gross_cents, headcount, LAG(gross_cents) OVER (ORDER BY period_start) AS "
        "prev_gross_cents FROM periods) SELECT period_start, runs, gross_cents, "
        "headcount, gross_cents / MAX(headcount, 1) AS per_head_cents, "
        "COALESCE(prev_gross_cents, 0) AS prev_gross_cents, CASE WHEN prev_gross_cents IS "
        "NULL THEN 0 ELSE (gross_cents - prev_gross_cents) * 10000 / "
        "MAX(prev_gross_cents, 1) END AS growth_bp FROM sequenced ORDER BY period_start"
    ),
    alert=("growth_bp", 500),
)

report(
    "payroll_timesheet_coverage",
    "finance",
    "Approved payroll headcount against approved timesheets",
    (
        "WITH runs AS (SELECT p.code AS code, p.period_start AS period_start, "
        "p.period_end AS period_end, p.status AS status, p.gross_total AS gross_cents, "
        "p.headcount AS headcount, (SELECT COUNT(DISTINCT t.agent) FROM timesheet t "
        "WHERE t.status IN ('approved','paid') AND t.period_start <= p.period_end AND "
        "p.period_start <= t.period_end) AS timesheet_agents FROM payroll_run p WHERE "
        "p.status IN ('approved','paid')) SELECT code, period_start, period_end, status, "
        "gross_cents, headcount, timesheet_agents, timesheet_agents * 10000 / "
        "MAX(headcount, 1) AS coverage_bp, headcount - timesheet_agents AS gap FROM runs "
        "ORDER BY period_start, code"
    ),
    alert=("gap", 0),
)
