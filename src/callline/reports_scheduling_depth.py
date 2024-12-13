"""Report declarations: scheduling depth views.

Second-order scheduling views: shift agent load, swap requester
load, absence agent load, leave agent load, overtime agent load,
holiday paid mix, queue absence depth, and agent leave depth.
"""

from callline.reports_engine import report

report(
    "shift_agent_load",
    "scheduling",
    "Shifts by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS shifts, SUM(s.status = 'completed') AS completed, "
        "SUM(s.status = 'missed') AS missed, SUM(s.planned_break_minutes) AS break_minutes "
        "FROM shift s JOIN agent a ON a.id = s.agent GROUP BY a.name ORDER BY a.name"
    ),
    alert=("missed", 2),
)
report(
    "swap_requester_load",
    "scheduling",
    "Swaps by requester",
    (
        "SELECT a.name AS agent, COUNT(*) AS swaps, SUM(w.status = 'completed') AS completed, "
        "SUM(w.status = 'rejected') AS rejected FROM shift_swap w "
        "JOIN agent a ON a.id = w.requester GROUP BY a.name ORDER BY a.name"
    ),
)
report(
    "absence_agent_load",
    "scheduling",
    "Absences by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS absences, SUM(b.kind = 'sick') AS sick, "
        "SUM(b.status = 'verified') AS verified FROM absence b "
        "JOIN agent a ON a.id = b.agent GROUP BY a.name ORDER BY a.name"
    ),
)
report(
    "leave_agent_load",
    "scheduling",
    "Leave by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS requests, SUM(l.days) AS days, "
        "SUM(l.status = 'approved') AS approved FROM leave_request l "
        "JOIN agent a ON a.id = l.agent GROUP BY a.name ORDER BY a.name"
    ),
    alert=("days", 20),
)
report(
    "overtime_agent_load",
    "scheduling",
    "Overtime by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS requests, SUM(o.hours) AS hours, "
        "SUM(o.status = 'worked') AS worked FROM overtime_request o "
        "JOIN agent a ON a.id = o.agent GROUP BY a.name ORDER BY a.name"
    ),
    alert=("hours", 20),
)
report(
    "holiday_paid_mix",
    "scheduling",
    "Holidays by paid flag",
    (
        "SELECT paid, COUNT(*) AS holidays, SUM(status = 'observed') AS observed, "
        "MIN(holiday_date) AS first_holiday FROM holiday GROUP BY paid ORDER BY paid"
    ),
)
report(
    "queue_absence_depth",
    "scheduling",
    "Absence depth by queue",
    (
        "SELECT q.name AS queue, COUNT(DISTINCT s.agent) AS agents, "
        "(SELECT COUNT(*) FROM absence b WHERE b.agent IN "
        "(SELECT agent FROM shift WHERE queue = q.id)) AS absences "
        "FROM shift s JOIN queue q ON q.id = s.queue GROUP BY q.name ORDER BY q.name"
    ),
)
report(
    "agent_leave_depth",
    "scheduling",
    "Leave depth by agent",
    (
        "SELECT a.name AS agent, "
        "(SELECT COALESCE(SUM(days), 0) FROM leave_request l WHERE l.agent = a.id) AS leave_days, "
        "(SELECT COUNT(*) FROM absence b WHERE b.agent = a.id) AS absences, "
        "(SELECT COALESCE(SUM(hours), 0) FROM overtime_request o WHERE o.agent = a.id) "
        "AS overtime_hours FROM agent a "
        "WHERE EXISTS (SELECT 1 FROM leave_request l WHERE l.agent = a.id) ORDER BY a.name"
    ),
)
