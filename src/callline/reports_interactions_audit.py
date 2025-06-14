"""interactions audit reports, declared from entity specs."""

from callline.reports_audit import declare_ageing, declare_audit, declare_trend
from callline.reports_profile import declare_profile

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

declare_profile(
    "call",
    "interaction",
    "callback",
    "ticket",
    "escalation",
    "survey_response",
)
