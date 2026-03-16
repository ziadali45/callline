"""workforce assurance reports, declared from entity specs."""

from callline.reports_assurance import declare_assurance_reports

declare_assurance_reports(
    "forecast",
    "staffing_plan",
    "adherence_event",
    "aux_code",
    "break_entry",
    "service_snapshot",
)
