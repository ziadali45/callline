"""facilities dependent and parent-context audit reports, derived."""

from callline.reports_dependents import declare_dependents, declare_parent_context

declare_dependents(
    "site",
    "vendor",
)

declare_parent_context(
    "workstation",
    "headset_asset",
    "software_license",
    "purchase_order",
)
