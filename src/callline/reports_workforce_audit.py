"""workforce audit reports, declared from entity specs."""

from callline.reports_audit import declare_audit

declare_audit(
    "forecast",
    "staffing_plan",
    "adherence_event",
    "aux_code",
    "break_entry",
    "service_snapshot",
)
