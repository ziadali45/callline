"""people dependent and parent-context audit reports, derived."""

from callline.reports_dependents import declare_dependents, declare_parent_context

declare_dependents(
    "agent",
    "team",
    "shift_pattern",
)

declare_parent_context(
    "agent",
    "team",
    "team_member",
    "agent_skill",
    "roster_entry",
)
