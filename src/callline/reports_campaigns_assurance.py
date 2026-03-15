"""campaigns assurance reports, declared from entity specs."""

from callline.reports_assurance import declare_assurance_reports

declare_assurance_reports(
    "campaign",
    "campaign_list",
    "lead",
    "lead_attempt",
    "script",
    "knowledge_article",
)
