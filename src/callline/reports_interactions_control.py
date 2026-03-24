"""interactions control reports, declared from entity specs."""

from callline.reports_control import declare_control_reports

declare_control_reports(
    "call",
    "interaction",
    "callback",
    "ticket",
    "escalation",
    "survey_response",
)
