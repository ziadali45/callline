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

report(
    "leave_overlap_pairs",
    "scheduling",
    "Overlapping approved leave between agents",
    (
        "SELECT a.name AS first_agent, b.name AS second_agent, x.kind AS first_kind, "
        "y.kind AS second_kind, MAX(x.starts_on, y.starts_on) AS overlap_starts_on, "
        "MIN(x.ends_on, y.ends_on) AS overlap_ends_on, "
        "CAST(julianday(MIN(x.ends_on, y.ends_on)) "
        "- julianday(MAX(x.starts_on, y.starts_on)) + 1 AS INTEGER) AS overlap_days "
        "FROM leave_request x "
        "JOIN leave_request y ON y.id > x.id AND y.agent != x.agent "
        "AND x.starts_on <= y.ends_on AND y.starts_on <= x.ends_on "
        "JOIN agent a ON a.id = x.agent JOIN agent b ON b.id = y.agent "
        "WHERE x.status IN ('approved', 'taken') AND y.status IN ('approved', 'taken') "
        "ORDER BY overlap_days DESC, first_agent, second_agent, overlap_starts_on"
    ),
    alert=("overlap_days", 2),
)

report(
    "leave_overlap_risk_by_team",
    "scheduling",
    "Overlapping approved leave risk by team",
    (
        "SELECT t.name AS team, COUNT(*) AS overlapping_pairs, "
        "SUM(CAST(julianday(MIN(x.ends_on, y.ends_on)) "
        "- julianday(MAX(x.starts_on, y.starts_on)) + 1 AS INTEGER)) AS overlap_days, "
        "MAX(CAST(julianday(MIN(x.ends_on, y.ends_on)) "
        "- julianday(MAX(x.starts_on, y.starts_on)) + 1 AS INTEGER)) "
        "AS longest_overlap_days "
        "FROM leave_request x "
        "JOIN leave_request y ON y.id > x.id AND y.agent != x.agent "
        "AND x.starts_on <= y.ends_on AND y.starts_on <= x.ends_on "
        "JOIN team_member mx ON mx.agent = x.agent AND mx.status = 'active' "
        "JOIN team_member my ON my.agent = y.agent AND my.status = 'active' "
        "AND my.team = mx.team "
        "JOIN team t ON t.id = mx.team "
        "WHERE x.status IN ('approved', 'taken') AND y.status IN ('approved', 'taken') "
        "GROUP BY t.name ORDER BY overlapping_pairs DESC, t.name"
    ),
    alert=("overlapping_pairs", 0),
)

report(
    "absence_pattern_by_agent",
    "scheduling",
    "Absence pattern by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS absences, "
        "SUM(b.kind = 'sick') AS sick, SUM(b.kind = 'unauthorised') AS unauthorised, "
        "SUM(b.kind = 'emergency') AS emergency, SUM(b.kind = 'other') AS other_kind, "
        "SUM(b.status IN ('verified', 'closed')) AS verified, "
        "MIN(b.absence_date) AS first_absence, MAX(b.absence_date) AS last_absence, "
        "CAST(julianday(MAX(b.absence_date)) - julianday(MIN(b.absence_date)) + 1 "
        "AS INTEGER) AS span_days, "
        "COUNT(*) * 10000 / CAST(julianday(MAX(b.absence_date)) "
        "- julianday(MIN(b.absence_date)) + 1 AS INTEGER) AS density_pct_x100 "
        "FROM absence b JOIN agent a ON a.id = b.agent "
        "GROUP BY a.name ORDER BY absences DESC, a.name"
    ),
    alert=("absences", 2),
)

report(
    "absence_by_weekday_kind",
    "scheduling",
    "Absences by weekday and kind",
    (
        "SELECT CAST(strftime('%w', absence_date) AS INTEGER) AS weekday, kind, "
        "COUNT(*) AS absences, "
        "COUNT(*) * 10000 / (SELECT COUNT(*) FROM absence) AS share_pct_x100 "
        "FROM absence GROUP BY weekday, kind ORDER BY weekday, kind"
    ),
    alert=("absences", 3),
)

report(
    "absence_notice_lag_by_agent",
    "scheduling",
    "Absence notice timing by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS absences, "
        "SUM(b.notified_at IS NOT NULL) AS notified, "
        "SUM(b.notified_at IS NOT NULL AND date(b.notified_at) > b.absence_date) "
        "AS late_notice, "
        "SUM(b.notified_at IS NOT NULL AND date(b.notified_at) = b.absence_date) "
        "AS same_day_notice, "
        "SUM(b.notified_at IS NOT NULL AND date(b.notified_at) < b.absence_date) "
        "AS early_notice, "
        "SUM(b.status = 'reported') AS still_reported "
        "FROM absence b JOIN agent a ON a.id = b.agent "
        "GROUP BY a.name ORDER BY late_notice DESC, a.name"
    ),
    alert=("late_notice", 0),
)

report(
    "roster_publication_backlog_by_queue",
    "scheduling",
    "Unpublished roster backlog by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS entries, "
        "SUM(r.status = 'planned') AS planned, SUM(r.status = 'published') AS published, "
        "SUM(r.status = 'worked') AS worked, SUM(r.status = 'absent') AS absent, "
        "SUM(r.status = 'cancelled') AS cancelled, "
        "SUM(r.status = 'planned') * 10000 / COUNT(*) AS unpublished_pct_x100, "
        "MIN(CASE WHEN r.status = 'planned' THEN r.work_date END) AS earliest_planned_date "
        "FROM roster_entry r JOIN queue q ON q.id = r.queue "
        "GROUP BY q.name ORDER BY unpublished_pct_x100 DESC, q.name"
    ),
    alert=("planned", 0),
)

report(
    "roster_outcome_by_pattern",
    "scheduling",
    "Roster outcomes and planned breaks by shift pattern",
    (
        "SELECT p.name AS pattern, p.status AS pattern_status, "
        "p.break_minutes AS break_minutes, COUNT(r.id) AS entries, "
        "COALESCE(SUM(r.status = 'planned'), 0) AS planned, "
        "COALESCE(SUM(r.status = 'published'), 0) AS published, "
        "COALESCE(SUM(r.status = 'worked'), 0) AS worked, "
        "COALESCE(SUM(r.status = 'absent'), 0) AS absent, "
        "COALESCE(SUM(r.status = 'cancelled'), 0) AS cancelled, "
        "CASE WHEN COALESCE(SUM(r.status IN ('worked', 'absent')), 0) = 0 THEN 0 "
        "ELSE SUM(r.status = 'worked') * 10000 "
        "/ SUM(r.status IN ('worked', 'absent')) END AS worked_pct_x100, "
        "COUNT(r.id) * p.break_minutes AS planned_break_total "
        "FROM shift_pattern p LEFT JOIN roster_entry r ON r.pattern = p.id "
        "GROUP BY p.name, p.status, p.break_minutes ORDER BY entries DESC, p.name"
    ),
    alert=("absent", 1),
)

report(
    "swap_completion_by_requester",
    "scheduling",
    "Shift swap completion by requester",
    (
        "SELECT a.name AS requester, COUNT(*) AS swaps, "
        "SUM(w.status = 'completed') AS completed, SUM(w.status = 'rejected') AS rejected, "
        "SUM(w.status IN ('requested', 'approved')) AS open_swaps, "
        "SUM(w.status = 'completed') * 10000 / COUNT(*) AS completion_pct_x100 "
        "FROM shift_swap w JOIN agent a ON a.id = w.requester "
        "GROUP BY a.name ORDER BY open_swaps DESC, a.name"
    ),
    alert=("open_swaps", 1),
)

report(
    "swap_cover_load_by_agent",
    "scheduling",
    "Shift swap cover load by agent",
    (
        "SELECT a.name AS cover, COUNT(*) AS covers, "
        "SUM(w.status = 'completed') AS completed, SUM(w.status = 'rejected') AS rejected, "
        "SUM(w.status IN ('requested', 'approved')) AS open_covers, "
        "COUNT(DISTINCT w.requester) AS requesters "
        "FROM shift_swap w JOIN agent a ON a.id = w.cover "
        "GROUP BY a.name ORDER BY completed DESC, covers DESC, a.name"
    ),
    alert=("completed", 2),
)

report(
    "holiday_staffing",
    "scheduling",
    "Roster and shift staffing on holidays",
    (
        "SELECT h.name AS holiday, h.holiday_date AS holiday_date, h.paid AS paid, "
        "h.status AS status, COALESCE(r.entries, 0) AS roster_entries, "
        "COALESCE(r.agents, 0) AS rostered_agents, COALESCE(s.shifts, 0) AS shifts, "
        "COALESCE(s.agents, 0) AS shift_agents, "
        "COALESCE(s.scheduled_minutes, 0) AS scheduled_minutes, "
        "CASE WHEN COALESCE(s.shifts, 0) = 0 THEN 1 ELSE 0 END AS unstaffed "
        "FROM holiday h "
        "LEFT JOIN (SELECT work_date, COUNT(*) AS entries, COUNT(DISTINCT agent) AS agents "
        "FROM roster_entry WHERE status IN ('published', 'worked') "
        "GROUP BY work_date) r ON r.work_date = h.holiday_date "
        "LEFT JOIN (SELECT date(starts_at) AS work_date, COUNT(*) AS shifts, "
        "COUNT(DISTINCT agent) AS agents, "
        "SUM((strftime('%s', ends_at) - strftime('%s', starts_at)) / 60) "
        "AS scheduled_minutes FROM shift "
        "WHERE status IN ('scheduled', 'in_progress', 'completed') "
        "GROUP BY date(starts_at)) s ON s.work_date = h.holiday_date "
        "ORDER BY h.holiday_date, h.name"
    ),
    alert=("unstaffed", 0),
)

report(
    "break_minute_load_by_agent",
    "scheduling",
    "Planned break load by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS shifts, "
        "SUM((strftime('%s', s.ends_at) - strftime('%s', s.starts_at)) / 60) "
        "AS scheduled_minutes, SUM(s.planned_break_minutes) AS break_minutes, "
        "SUM((strftime('%s', s.ends_at) - strftime('%s', s.starts_at)) / 60 "
        "- s.planned_break_minutes) AS net_minutes, "
        "SUM(s.planned_break_minutes) * 10000 "
        "/ SUM((strftime('%s', s.ends_at) - strftime('%s', s.starts_at)) / 60) "
        "AS break_pct_x100, "
        "SUM(s.planned_break_minutes) * 100 / COUNT(*) AS break_per_shift_x100 "
        "FROM shift s JOIN agent a ON a.id = s.agent "
        "WHERE s.status IN ('scheduled', 'in_progress', 'completed') "
        "GROUP BY a.name ORDER BY break_pct_x100 DESC, a.name"
    ),
    alert=("break_pct_x100", 1500),
)

report(
    "agent_hours_balance",
    "scheduling",
    "Shift, overtime, leave and absence balance by agent",
    (
        "SELECT a.name AS agent, a.status AS status, COALESCE(s.shifts, 0) AS shifts, "
        "COALESCE(s.net_minutes, 0) AS net_shift_minutes, "
        "COALESCE(o.hours, 0) AS overtime_hours, "
        "COALESCE(o.hours, 0) * 60 AS overtime_minutes, "
        "COALESCE(s.net_minutes, 0) + COALESCE(o.hours, 0) * 60 AS worked_minutes, "
        "COALESCE(l.days, 0) AS leave_days, COALESCE(b.absences, 0) AS absences, "
        "COALESCE(s.net_minutes, 0) + COALESCE(o.hours, 0) * 60 "
        "+ COALESCE(l.days, 0) * 480 AS committed_minutes "
        "FROM agent a "
        "LEFT JOIN (SELECT agent, COUNT(*) AS shifts, "
        "SUM((strftime('%s', ends_at) - strftime('%s', starts_at)) / 60 "
        "- planned_break_minutes) AS net_minutes FROM shift "
        "WHERE status IN ('scheduled', 'in_progress', 'completed') GROUP BY agent) s "
        "ON s.agent = a.id "
        "LEFT JOIN (SELECT agent, SUM(hours) AS hours FROM overtime_request "
        "WHERE status IN ('approved', 'worked') GROUP BY agent) o ON o.agent = a.id "
        "LEFT JOIN (SELECT agent, SUM(days) AS days FROM leave_request "
        "WHERE status IN ('approved', 'taken') GROUP BY agent) l ON l.agent = a.id "
        "LEFT JOIN (SELECT agent, COUNT(*) AS absences FROM absence GROUP BY agent) b "
        "ON b.agent = a.id "
        "WHERE a.status IN ('training', 'active', 'on_leave') "
        "ORDER BY worked_minutes DESC, a.name"
    ),
    alert=("worked_minutes", 10000),
)
