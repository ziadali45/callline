"""Report declarations: scheduling."""

from callline.reports_engine import report

report(
    "shifts_by_status",
    "scheduling",
    "Shifts by status",
    ("SELECT status, COUNT(*) AS shifts FROM shift GROUP BY status ORDER BY status "),
)

report(
    "absence_by_kind",
    "scheduling",
    "Absence by kind",
    ("SELECT kind, COUNT(*) AS absences FROM absence GROUP BY kind ORDER BY absences DESC "),
)

report(
    "leave_by_kind",
    "scheduling",
    "Approved leave days by kind",
    (
        "SELECT kind, COUNT(*) AS requests, SUM(days) AS days FROM leave_request "
        "WHERE status IN ('approved','taken') GROUP BY kind ORDER BY days DESC "
    ),
)

report(
    "swap_outcomes",
    "scheduling",
    "Shift swap outcomes",
    ("SELECT status, COUNT(*) AS swaps FROM shift_swap GROUP BY status ORDER BY status "),
)

report(
    "holidays_upcoming",
    "scheduling",
    "Holidays from a date",
    (
        "SELECT name, holiday_date, paid FROM holiday WHERE holiday_date >= "
        ":from_date ORDER BY holiday_date "
    ),
)

report(
    "shift_hours_by_queue",
    "scheduling",
    "Scheduled shift count by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS shifts, SUM(s.planned_break_minutes) "
        "AS break_minutes FROM shift s JOIN queue q ON q.id = s.queue WHERE "
        "s.status IN ('scheduled','in_progress','completed') GROUP BY q.name ORDER "
        "BY shifts DESC "
    ),
)

report(
    "leave_days_by_agent",
    "scheduling",
    "Approved leave days by agent",
    (
        "SELECT a.name AS agent, SUM(l.days) AS days FROM leave_request l JOIN "
        "agent a ON a.id = l.agent WHERE l.status IN ('approved','taken') GROUP BY "
        "a.name ORDER BY days DESC "
    ),
    alert=("days", 20),
)

