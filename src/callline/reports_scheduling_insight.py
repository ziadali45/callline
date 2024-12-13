"""Report declarations: scheduling insight depth.

Second-order scheduling views: shift break load, swap cover load,
absence weekday mix, leave kind load, overtime rate mix, holiday
site load, agent schedule depth, and queue shift mix.
Shares are basis points; averages are integer hundredths.
"""

from callline.reports_engine import report

report(
    "shift_break_load_by_queue",
    "scheduling",
    "Shift break load by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS shifts, SUM(s.status = 'completed') AS completed, "
        "SUM(s.status = 'missed') AS missed, SUM(s.planned_break_minutes) AS break_minutes, "
        "SUM(s.planned_break_minutes) * 100 / COUNT(*) AS avg_break_x100, "
        "MAX(s.planned_break_minutes) AS max_break, COUNT(DISTINCT s.agent) AS agents "
        "FROM shift s JOIN queue q ON q.id = s.queue GROUP BY q.name ORDER BY q.name"
    ),
    alert=("missed", 2),
)
report(
    "swap_cover_demand_by_agent",
    "scheduling",
    "Swap cover load by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS swaps, SUM(w.status = 'requested') AS requested, "
        "SUM(w.status = 'completed') AS completed, SUM(w.status = 'rejected') AS rejected, "
        "COUNT(DISTINCT w.requester) AS requesters FROM shift_swap w "
        "JOIN agent a ON a.id = w.cover GROUP BY a.name ORDER BY a.name"
    ),
    alert=("requested", 3),
)
report(
    "absence_weekday_mix",
    "scheduling",
    "Absences by weekday",
    (
        "SELECT CAST(strftime('%w', absence_date) AS INTEGER) AS weekday, COUNT(*) AS absences, "
        "SUM(kind = 'sick') AS sick, SUM(kind = 'unauthorised') AS unauthorised, "
        "SUM(status = 'verified') AS verified, COUNT(DISTINCT agent) AS agents "
        "FROM absence GROUP BY weekday ORDER BY weekday"
    ),
    alert=("unauthorised", 1),
)
report(
    "leave_kind_load",
    "scheduling",
    "Leave load by kind",
    (
        "SELECT kind, COUNT(*) AS requests, SUM(days) AS days, "
        "SUM(days) * 100 / COUNT(*) AS avg_days_x100, SUM(status = 'approved') AS approved, "
        "SUM(status = 'taken') AS taken, COUNT(DISTINCT agent) AS agents "
        "FROM leave_request GROUP BY kind ORDER BY kind"
    ),
)
report(
    "overtime_rate_mix",
    "scheduling",
    "Overtime by rate multiplier",
    (
        "SELECT rate_multiplier_pct, COUNT(*) AS requests, SUM(hours) AS hours, "
        "SUM(status = 'approved') AS approved, SUM(status = 'worked') AS worked, "
        "COUNT(DISTINCT agent) AS agents FROM overtime_request "
        "GROUP BY rate_multiplier_pct ORDER BY rate_multiplier_pct"
    ),
)
report(
    "holiday_site_load",
    "scheduling",
    "Holidays by site",
    (
        "SELECT COALESCE(s.name, 'all sites') AS site, COUNT(*) AS holidays, "
        "SUM(h.paid) AS paid, SUM(h.status = 'observed') AS observed, "
        "MIN(h.holiday_date) AS first_holiday, MAX(h.holiday_date) AS last_holiday "
        "FROM holiday h LEFT JOIN site s ON s.id = h.site GROUP BY site ORDER BY site"
    ),
)
report(
    "agent_schedule_depth",
    "scheduling",
    "Schedule depth by agent",
    (
        "SELECT a.name AS agent, "
        "(SELECT COUNT(*) FROM shift s WHERE s.agent = a.id) AS shifts, "
        "(SELECT COUNT(*) FROM absence b WHERE b.agent = a.id) AS absences, "
        "(SELECT COALESCE(SUM(days), 0) FROM leave_request l WHERE l.agent = a.id "
        "AND l.status IN ('approved','taken')) AS leave_days, "
        "(SELECT COALESCE(SUM(hours), 0) FROM overtime_request o WHERE o.agent = a.id "
        "AND o.status IN ('approved','worked')) AS overtime_hours FROM agent a "
        "WHERE EXISTS (SELECT 1 FROM shift s WHERE s.agent = a.id) ORDER BY a.name"
    ),
)
report(
    "queue_shift_mix",
    "scheduling",
    "Shift mix by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS shifts, "
        "SUM(s.status = 'scheduled') AS scheduled, SUM(s.status = 'completed') AS completed, "
        "SUM(s.status = 'cancelled') AS cancelled, COUNT(DISTINCT s.agent) AS agents, "
        "SUM(s.status = 'completed') * 10000 / COUNT(*) AS completed_bp "
        "FROM shift s JOIN queue q ON q.id = s.queue GROUP BY q.name ORDER BY q.name"
    ),
)
