"""telephony control reports, declared from entity specs."""

from callline.reports_control import declare_control_reports

declare_control_reports(
    "trunk",
    "extension",
    "ivr_flow",
    "ivr_node",
    "recording",
    "retention_policy",
)
