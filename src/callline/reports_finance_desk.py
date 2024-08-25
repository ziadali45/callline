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
