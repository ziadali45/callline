"""Finance-desk pay reports: timesheets, bonuses, referrals, liabilities.

Hours count toward overtime shares only once a sheet is approved or
paid; backlog sheets are the open and submitted ones. Money is integer
cents, ratios are integer basis points (multiplication before
division), and ages are whole ``unixepoch`` days at ``:as_of``.
"""

from callline.reports_engine import report

report(
    "timesheet_overtime_share_by_agent",
    "finance",
    "Approved overtime share by agent",
    (
        "WITH per_agent AS (SELECT a.name AS agent, COUNT(*) AS sheets, SUM(CASE WHEN "
        "t.status IN ('approved','paid') THEN t.regular_hours ELSE 0 END) AS "
        "regular_hours, SUM(CASE WHEN t.status IN ('approved','paid') THEN "
        "t.overtime_hours ELSE 0 END) AS overtime_hours, SUM(t.status = 'paid') AS "
        "paid_sheets, SUM(t.status IN ('open','submitted')) AS unapproved_sheets FROM "
        "timesheet t JOIN agent a ON a.id = t.agent GROUP BY a.id, a.name) SELECT agent, "
        "sheets, regular_hours, overtime_hours, regular_hours + overtime_hours AS "
        "total_hours, overtime_hours * 10000 / MAX(regular_hours + overtime_hours, 1) AS "
        "overtime_bp, paid_sheets, unapproved_sheets FROM per_agent "
        "ORDER BY overtime_bp DESC, agent"
    ),
    alert=("overtime_bp", 1000),
)

report(
    "timesheet_period_load",
    "finance",
    "Timesheet load by period start",
    (
        "WITH periods AS (SELECT period_start, COUNT(*) AS sheets, COUNT(DISTINCT agent) "
        "AS agents, SUM(regular_hours) AS regular_hours, SUM(overtime_hours) AS "
        "overtime_hours FROM timesheet GROUP BY period_start) SELECT period_start, "
        "sheets, agents, regular_hours, overtime_hours, regular_hours + overtime_hours "
        "AS total_hours, (regular_hours + overtime_hours) * 10 / sheets AS "
        "avg_total_hours_x10, overtime_hours * 10000 / MAX(regular_hours + "
        "overtime_hours, 1) AS overtime_bp FROM periods ORDER BY period_start"
    ),
    alert=("overtime_bp", 800),
)

report(
    "timesheet_approval_backlog",
    "finance",
    "Unapproved timesheet backlog by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS backlog_sheets, MIN(t.period_start) AS "
        "oldest_period_start, (unixepoch(:as_of) - unixepoch(MIN(t.period_start))) / "
        "86400 AS age_days, SUM(t.regular_hours) AS regular_hours, SUM(t.overtime_hours) "
        "AS overtime_hours, SUM(t.regular_hours + t.overtime_hours) AS total_hours FROM "
        "timesheet t JOIN agent a ON a.id = t.agent WHERE t.status IN "
        "('open','submitted') GROUP BY a.id, a.name ORDER BY total_hours DESC, agent"
    ),
    alert=("age_days", 7),
)
