"""campaigns audit reports, declared from entity specs."""

from callline.reports_audit import declare_ageing, declare_audit, declare_trend

declare_audit(
    "campaign",
    "campaign_list",
    "lead",
    "lead_attempt",
    "script",
    "knowledge_article",
)

declare_ageing(
    "campaign",
    "campaign_list",
    "lead",
    "lead_attempt",
    "script",
    "knowledge_article",
)

declare_trend(
    "campaign",
    "campaign_list",
    "lead",
    "lead_attempt",
    "script",
    "knowledge_article",
)
