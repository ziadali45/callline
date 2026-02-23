"""Scheduling review reports: shift cover, swaps, leave liability.

Durations derive from stamp differences in whole minutes; leave and
overtime totals stay in declared days and hours, never floats.
"""

from callline.reports_engine import report

report(
    "shift_cover_review",
    "scheduling",
    "Shift cover by queue and status",
    (
        "SELECT q.code AS queue, s.status AS status, COUNT(*) AS shifts, "
        "COUNT(DISTINCT s.agent) AS agents, SUM((unixepoch(s.ends_at) - "
        "unixepoch(s.starts_at)) / 60) AS shift_minutes, SUM(s.planned_break_minutes) "
        "AS break_minutes, MIN(s.starts_at) AS first_start FROM shift s JOIN queue q "
        "ON q.id = s.queue GROUP BY q.id, s.status ORDER BY q.code, s.status"
    ),
)

report(
    "agent_shift_load_review",
    "scheduling",
    "Shift load per agent from the as-of date",
    (
        "SELECT a.code AS agent, a.name AS name, (SELECT COUNT(*) FROM shift s WHERE "
        "s.agent = a.id AND date(s.starts_at) >= :as_of AND s.status IN "
        "('scheduled','in_progress')) AS upcoming_shifts, (SELECT "
        "COALESCE(SUM((unixepoch(s.ends_at) - unixepoch(s.starts_at)) / 60), 0) FROM "
        "shift s WHERE s.agent = a.id AND date(s.starts_at) >= :as_of AND s.status IN "
        "('scheduled','in_progress')) AS upcoming_minutes, (SELECT COUNT(*) FROM "
        "shift s WHERE s.agent = a.id AND s.status = 'missed') AS missed_shifts, "
        "(SELECT COUNT(*) FROM absence b WHERE b.agent = a.id) AS absences FROM agent "
        "a WHERE a.status = 'active' ORDER BY upcoming_minutes DESC, a.code"
    ),
)

report(
    "swap_fairness_review",
    "scheduling",
    "Shift-swap requests by requester and status",
    (
        "SELECT a.code AS requester, w.status AS status, COUNT(*) AS swaps, "
        "COUNT(DISTINCT w.cover) AS covers, SUM(w.cover = w.requester) AS self_covers "
        "FROM shift_swap w JOIN agent a ON a.id = w.requester GROUP BY a.id, w.status "
        "ORDER BY a.code, w.status"
    ),
)

report(
    "absence_kind_review",
    "scheduling",
    "Absences by kind and status",
    (
        "SELECT kind, status, COUNT(*) AS absences, COUNT(DISTINCT agent) AS agents, "
        "MIN(absence_date) AS first_absence, MAX(absence_date) AS last_absence FROM "
        "absence GROUP BY kind, status ORDER BY kind, status"
    ),
)

report(
    "leave_liability_review",
    "scheduling",
    "Leave liability by kind and status",
    (
        "SELECT kind, status, COUNT(*) AS requests, SUM(days) AS days, COUNT(DISTINCT "
        "agent) AS agents, MIN(starts_on) AS earliest_start, MAX(ends_on) AS "
        "latest_end FROM leave_request GROUP BY kind, status ORDER BY kind, status"
    ),
)

report(
    "overtime_load_review",
    "scheduling",
    "Overtime load per agent and status",
    (
        "SELECT a.code AS agent, o.status AS status, COUNT(*) AS requests, "
        "SUM(o.hours) AS hours, MAX(o.rate_multiplier_pct) AS highest_multiplier, "
        "SUM(o.hours * o.rate_multiplier_pct) AS weighted_hours FROM overtime_request "
        "o JOIN agent a ON a.id = o.agent GROUP BY a.id, o.status ORDER BY a.code, "
        "o.status"
    ),
)

report(
    "holiday_cover_review",
    "scheduling",
    "Holiday cover by site",
    (
        "SELECT COALESCE(s.code, 'all-sites') AS site, COUNT(*) AS holidays, "
        "SUM(h.paid) AS paid_holidays, SUM(h.status = 'observed') AS observed, "
        "MIN(h.holiday_date) AS first_holiday, MAX(h.holiday_date) AS last_holiday "
        "FROM holiday h LEFT JOIN site s ON s.id = h.site GROUP BY s.id ORDER BY site"
    ),
)

report(
    "shift_break_ratio_review",
    "scheduling",
    "Planned break ratio per queue",
    (
        "SELECT q.code AS queue, COUNT(s.id) AS shifts, SUM((unixepoch(s.ends_at) - "
        "unixepoch(s.starts_at)) / 60) AS shift_minutes, SUM(s.planned_break_minutes) "
        "AS break_minutes, SUM(s.planned_break_minutes) * 10000 / "
        "MAX(SUM((unixepoch(s.ends_at) - unixepoch(s.starts_at)) / 60), 1) AS "
        "break_bp FROM queue q JOIN shift s ON s.queue = q.id WHERE s.status <> "
        "'cancelled' GROUP BY q.id ORDER BY break_bp DESC, q.code"
    ),
)
