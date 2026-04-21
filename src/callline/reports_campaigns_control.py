"""campaigns control reports, declared from entity specs."""

from callline.reports_control import declare_control_reports

declare_control_reports(
    "campaign",
    "campaign_list",
    "lead",
    "lead_attempt",
    "script",
    "knowledge_article",
)
