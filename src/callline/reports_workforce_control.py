"""workforce control reports, declared from entity specs."""

from callline.reports_control import declare_control_reports

declare_control_reports(
    "forecast",
    "staffing_plan",
    "adherence_event",
    "aux_code",
    "break_entry",
    "service_snapshot",
)
