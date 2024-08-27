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

report(
    "bonus_decision_rate_by_reason",
    "finance",
    "Bonus decision rate by reason",
    (
        "SELECT reason, COUNT(*) AS awards, SUM(status = 'nominated') AS nominated, "
        "SUM(status = 'approved') AS approved, SUM(status = 'paid') AS paid, "
        "SUM(status = 'rejected') AS rejected, SUM(status IN "
        "('approved','paid','rejected')) AS decided, SUM(status IN ('approved','paid')) * "
        "10000 / MAX(SUM(status IN ('approved','paid','rejected')), 1) AS approval_bp, "
        "SUM(amount) AS amount_cents, SUM(CASE WHEN status = 'paid' THEN amount ELSE 0 "
        "END) AS paid_cents, SUM(amount) / COUNT(*) AS avg_award_cents FROM bonus_award "
        "GROUP BY reason ORDER BY approval_bp DESC, reason"
    ),
    alert=("nominated", 0),
)

report(
    "bonus_nomination_ageing",
    "finance",
    "Nominated bonuses awaiting a decision",
    (
        "SELECT b.code AS code, a.name AS agent, b.reason AS reason, b.amount AS "
        "amount_cents, b.awarded_on AS awarded_on, (unixepoch(:as_of) - "
        "unixepoch(b.awarded_on)) / 86400 AS age_days, CASE WHEN (unixepoch(:as_of) - "
        "unixepoch(b.awarded_on)) / 86400 <= 14 THEN 'fresh' WHEN (unixepoch(:as_of) - "
        "unixepoch(b.awarded_on)) / 86400 <= 30 THEN 'ageing' ELSE 'stale' END AS age_band "
        "FROM bonus_award b JOIN agent a ON a.id = b.agent WHERE b.status = 'nominated' "
        "ORDER BY age_days DESC, code"
    ),
    alert=("age_days", 30),
)

report(
    "referral_conversion_by_referrer",
    "finance",
    "Referral conversion by referrer",
    (
        "SELECT a.name AS referrer, COUNT(*) AS referrals, SUM(r.status = 'screening') AS "
        "screening, SUM(r.status = 'hired') AS hired, SUM(r.status = 'bonus_paid') AS "
        "bonus_paid, SUM(r.status = 'rejected') AS rejected, SUM(r.status IN "
        "('hired','bonus_paid')) AS converted, SUM(r.status IN ('hired','bonus_paid')) * "
        "10000 / MAX(SUM(r.status IN ('hired','bonus_paid','rejected')), 1) AS "
        "conversion_bp, SUM(r.bonus) AS bonus_cents, SUM(CASE WHEN r.status = "
        "'bonus_paid' THEN r.bonus ELSE 0 END) AS paid_bonus_cents, SUM(r.status IN "
        "('submitted','screening')) AS pending FROM referral r JOIN agent a ON a.id = "
        "r.referrer GROUP BY a.id, a.name ORDER BY conversion_bp DESC, referrer"
    ),
    alert=("pending", 0),
)

report(
    "referral_bonus_exposure",
    "finance",
    "Referral bonus exposure by status",
    (
        "SELECT status, COUNT(*) AS referrals, SUM(bonus) AS bonus_cents, SUM(bonus) / "
        "COUNT(*) AS avg_bonus_cents, SUM(bonus) * 10000 / MAX((SELECT SUM(bonus) FROM "
        "referral), 1) AS share_bp, MAX(bonus) AS largest_cents FROM referral "
        "GROUP BY status ORDER BY bonus_cents DESC, status"
    ),
    alert=("share_bp", 3000),
)
