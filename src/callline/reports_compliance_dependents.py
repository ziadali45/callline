"""compliance dependent and parent-context audit reports, derived."""

from callline.reports_dependents import declare_dependents, declare_parent_context

declare_dependents(
    "compliance_check",
)

declare_parent_context(
    "audit_finding",
    "complaint",
)
