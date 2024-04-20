"""Second-order roster desk reports: coverage, reliability, and load.

Ratios are scaled integers (``*_pct_x100`` is percent times one hundred)
computed by cross-multiplying before dividing, so every figure is exact
integer arithmetic with no floating-point rounding.
"""

from callline.reports_engine import report

report(
    "queue_day_coverage",
    "scheduling",
    "Shift coverage by queue and day",
    (
        "SELECT q.name AS queue, date(s.starts_at) AS work_date, COUNT(*) AS shifts, "
        "COUNT(DISTINCT s.agent) AS agents, "
        "SUM((strftime('%s', s.ends_at) - strftime('%s', s.starts_at)) / 60) AS scheduled_minutes, "
        "SUM(s.planned_break_minutes) AS break_minutes, "
        "SUM((strftime('%s', s.ends_at) - strftime('%s', s.starts_at)) / 60 "
        "- s.planned_break_minutes) AS net_minutes "
        "FROM shift s JOIN queue q ON q.id = s.queue "
        "WHERE s.status IN ('scheduled', 'in_progress', 'completed') "
        "GROUP BY q.name, work_date ORDER BY work_date, q.name"
    ),
)

report(
    "roster_coverage_gap_by_queue_day",
    "scheduling",
    "Rostered entries against shifts by queue and day",
    (
        "SELECT q.name AS queue, k.work_date AS work_date, "
        "COALESCE(r.rostered, 0) AS rostered, COALESCE(s.shifts, 0) AS shifts, "
        "COALESCE(r.rostered, 0) - COALESCE(s.shifts, 0) AS gap "
        "FROM (SELECT queue, work_date FROM roster_entry "
        "WHERE queue IS NOT NULL AND status IN ('published', 'worked') "
        "UNION SELECT queue, date(starts_at) FROM shift "
        "WHERE status IN ('scheduled', 'in_progress', 'completed')) k "
        "JOIN queue q ON q.id = k.queue "
        "LEFT JOIN (SELECT queue, work_date, COUNT(*) AS rostered FROM roster_entry "
        "WHERE queue IS NOT NULL AND status IN ('published', 'worked') "
        "GROUP BY queue, work_date) r ON r.queue = k.queue AND r.work_date = k.work_date "
        "LEFT JOIN (SELECT queue, date(starts_at) AS work_date, COUNT(*) AS shifts "
        "FROM shift WHERE status IN ('scheduled', 'in_progress', 'completed') "
        "GROUP BY queue, date(starts_at)) s "
        "ON s.queue = k.queue AND s.work_date = k.work_date "
        "ORDER BY k.work_date, q.name"
    ),
    alert=("gap", 0),
)

report(
    "missed_shift_rate_by_queue",
    "scheduling",
    "Missed shift rate by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS decided, "
        "SUM(s.status = 'completed') AS completed, SUM(s.status = 'missed') AS missed, "
        "SUM(s.status = 'missed') * 10000 / COUNT(*) AS missed_pct_x100 "
        "FROM shift s JOIN queue q ON q.id = s.queue "
        "WHERE s.status IN ('completed', 'missed') "
        "GROUP BY q.name ORDER BY missed_pct_x100 DESC, q.name"
    ),
    alert=("missed_pct_x100", 1000),
)

report(
    "missed_shift_rate_by_agent",
    "scheduling",
    "Missed shift rate by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS decided, "
        "SUM(s.status = 'completed') AS completed, SUM(s.status = 'missed') AS missed, "
        "SUM(s.status = 'missed') * 10000 / COUNT(*) AS missed_pct_x100 "
        "FROM shift s JOIN agent a ON a.id = s.agent "
        "WHERE s.status IN ('completed', 'missed') "
        "GROUP BY a.name ORDER BY missed_pct_x100 DESC, missed DESC, a.name"
    ),
    alert=("missed_pct_x100", 1000),
)

report(
    "overtime_concentration_by_agent",
    "scheduling",
    "Share of approved overtime held by each agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS requests, SUM(o.hours) AS hours, "
        "SUM(o.hours) * 10000 / (SELECT SUM(hours) FROM overtime_request "
        "WHERE status IN ('approved', 'worked')) AS share_pct_x100 "
        "FROM overtime_request o JOIN agent a ON a.id = o.agent "
        "WHERE o.status IN ('approved', 'worked') "
        "GROUP BY a.name ORDER BY hours DESC, a.name"
    ),
    alert=("share_pct_x100", 2500),
)

report(
    "overtime_concentration_by_team",
    "scheduling",
    "Share of approved overtime held by each team",
    (
        "SELECT t.name AS team, COUNT(*) AS requests, SUM(o.hours) AS hours, "
        "SUM(o.hours) * 10000 / (SELECT SUM(o2.hours) FROM overtime_request o2 "
        "JOIN team_member m2 ON m2.agent = o2.agent AND m2.status = 'active' "
        "WHERE o2.status IN ('approved', 'worked')) AS share_pct_x100 "
        "FROM overtime_request o "
        "JOIN team_member m ON m.agent = o.agent AND m.status = 'active' "
        "JOIN team t ON t.id = m.team "
        "WHERE o.status IN ('approved', 'worked') "
        "GROUP BY t.name ORDER BY hours DESC, t.name"
    ),
    alert=("share_pct_x100", 5000),
)

report(
    "overtime_premium_load_by_agent",
    "scheduling",
    "Premium-weighted overtime load by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS requests, SUM(o.hours) AS hours, "
        "SUM(o.hours * o.rate_multiplier_pct) AS premium_points, "
        "SUM(o.hours * o.rate_multiplier_pct) * 100 / SUM(o.hours) "
        "AS weighted_rate_pct_x100, MAX(o.rate_multiplier_pct) AS top_rate_pct "
        "FROM overtime_request o JOIN agent a ON a.id = o.agent "
        "WHERE o.status IN ('approved', 'worked') "
        "GROUP BY a.name ORDER BY premium_points DESC, a.name"
    ),
    alert=("premium_points", 1500),
)
