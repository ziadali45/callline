"""telephony dependent and parent-context audit reports, derived."""

from callline.reports_dependents import declare_dependents, declare_parent_context

declare_dependents(
    "ivr_flow",
)

declare_parent_context(
    "trunk",
    "extension",
    "ivr_flow",
    "ivr_node",
    "recording",
)
