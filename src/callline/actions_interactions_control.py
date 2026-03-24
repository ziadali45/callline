"""interactions control actions, declared from entity specs."""

from callline.actions_control import declare_control_actions

declare_control_actions(
    "call",
    "interaction",
    "callback",
    "ticket",
    "escalation",
    "survey_response",
)
