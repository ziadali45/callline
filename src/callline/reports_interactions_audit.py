"""interactions audit reports, declared from entity specs."""

from callline.reports_audit import declare_ageing, declare_audit, declare_trend

declare_audit(
    "call",
    "interaction",
    "callback",
    "ticket",
    "escalation",
    "survey_response",
)

declare_ageing(
    "call",
    "interaction",
    "callback",
    "ticket",
    "escalation",
    "survey_response",
)

declare_trend(
    "call",
    "interaction",
    "callback",
    "ticket",
    "escalation",
    "survey_response",
)
