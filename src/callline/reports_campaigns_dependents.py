"""campaigns dependent and parent-context audit reports, derived."""

from callline.reports_dependents import declare_dependents, declare_parent_context

declare_dependents(
    "campaign",
    "campaign_list",
    "lead",
)

declare_parent_context(
    "campaign",
    "campaign_list",
    "lead",
    "lead_attempt",
    "script",
)
