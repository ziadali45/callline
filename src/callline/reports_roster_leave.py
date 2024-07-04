"""Second-order (continued) roster desk reports: coverage, reliability, and load.

Ratios are scaled integers (``*_pct_x100`` is percent times one hundred)
computed by cross-multiplying before dividing, so every figure is exact
integer arithmetic with no floating-point rounding.
"""

from callline.reports_engine import report

report(
    "absence_by_weekday_kind",
    "scheduling",
    "Absences by weekday and kind",
    (
        "SELECT (strftime('%w', absence_date) + 0) AS weekday, kind, "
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
