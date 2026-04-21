"""interactions assurance actions, declared from entity specs."""

from callline.actions_assurance import declare_assurance_actions

declare_assurance_actions(
    "call",
    "interaction",
    "callback",
    "ticket",
    "escalation",
    "survey_response",
)
