"""telephony audit reports, declared from entity specs."""

from callline.reports_audit import declare_ageing, declare_audit

declare_audit(
    "trunk",
    "extension",
    "ivr_flow",
    "ivr_node",
    "recording",
    "retention_policy",
)

declare_ageing(
    "trunk",
    "extension",
    "ivr_flow",
    "ivr_node",
    "recording",
    "retention_policy",
)
