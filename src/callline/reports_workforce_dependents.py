"""workforce dependent and parent-context audit reports, derived."""

from callline.reports_dependents import declare_dependents, declare_parent_context

declare_dependents(
    "aux_code",
)

declare_parent_context(
    "forecast",
    "staffing_plan",
    "adherence_event",
    "break_entry",
    "service_snapshot",
)
