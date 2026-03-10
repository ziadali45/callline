"""interactions assurance reports, declared from entity specs."""

from callline.reports_assurance import declare_assurance_reports

declare_assurance_reports(
    "call",
    "interaction",
    "callback",
    "ticket",
    "escalation",
    "survey_response",
)
