"""telephony assurance reports, declared from entity specs."""

from callline.reports_assurance import declare_assurance_reports

declare_assurance_reports(
    "trunk",
    "extension",
    "ivr_flow",
    "ivr_node",
    "recording",
    "retention_policy",
)
