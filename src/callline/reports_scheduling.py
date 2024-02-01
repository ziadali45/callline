"""Report declarations: scheduling."""

from callline.reports_engine import declare
from callline.specs import ReportSpec

declare(
    ReportSpec(
        name="shifts_by_status",
        group="scheduling",
        title="Shifts by status",
        sql=("SELECT status, COUNT(*) AS shifts FROM shift GROUP BY status ORDER BY status "),
    )
)

declare(
    ReportSpec(
        name="absence_by_kind",
        group="scheduling",
        title="Absence by kind",
        sql=(
            "SELECT kind, COUNT(*) AS absences FROM absence GROUP BY kind ORDER BY absences DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="leave_by_kind",
        group="scheduling",
        title="Approved leave days by kind",
        sql=(
            "SELECT kind, COUNT(*) AS requests, SUM(days) AS days FROM leave_request "
            "WHERE status IN ('approved','taken') GROUP BY kind ORDER BY days DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="overtime_by_agent",
        group="scheduling",
        title="Overtime hours by agent",
        sql=(
            "SELECT a.name AS agent, SUM(o.hours) AS hours FROM overtime_request o "
            "JOIN agent a ON a.id = o.agent WHERE o.status IN ('approved','worked') "
            "GROUP BY a.name ORDER BY hours DESC "
        ),
        alert_column="hours",
        alert_above=40,
    )
)

declare(
    ReportSpec(
        name="swap_outcomes",
        group="scheduling",
        title="Shift swap outcomes",
        sql=("SELECT status, COUNT(*) AS swaps FROM shift_swap GROUP BY status ORDER BY status "),
    )
)

declare(
    ReportSpec(
        name="holidays_upcoming",
        group="scheduling",
        title="Holidays from a date",
        sql=(
            "SELECT name, holiday_date, paid FROM holiday WHERE holiday_date >= "
            ":from_date ORDER BY holiday_date "
        ),
        params=("from_date",),
    )
)

declare(
    ReportSpec(
        name="missed_shifts",
        group="scheduling",
        title="Missed shifts by agent",
        sql=(
            "SELECT a.name AS agent, COUNT(*) AS missed FROM shift s JOIN agent a ON "
            "a.id = s.agent WHERE s.status = 'missed' GROUP BY a.name ORDER BY missed "
            "DESC "
        ),
        alert_column="missed",
        alert_above=2,
    )
)

declare(
    ReportSpec(
        name="shift_hours_by_queue",
        group="scheduling",
        title="Scheduled shift count by queue",
        sql=(
            "SELECT q.name AS queue, COUNT(*) AS shifts, SUM(s.planned_break_minutes) "
            "AS break_minutes FROM shift s JOIN queue q ON q.id = s.queue WHERE "
            "s.status IN ('scheduled','in_progress','completed') GROUP BY q.name "
            "ORDER BY shifts DESC "
        ),
    )
)
