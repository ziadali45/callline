"""interactions dependent and parent-context audit reports, derived."""

from callline.reports_dependents import declare_dependents, declare_parent_context

declare_dependents(
    "call",
    "ticket",
)

declare_parent_context(
    "call",
    "interaction",
    "callback",
    "ticket",
    "escalation",
    "survey_response",
)
