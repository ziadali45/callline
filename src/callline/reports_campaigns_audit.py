"""campaigns audit reports, declared from entity specs."""

from callline.reports_audit import declare_ageing, declare_audit, declare_trend
from callline.reports_profile import declare_profile
from callline.reports_profile2 import declare_profile2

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

declare_profile(
    "campaign",
    "campaign_list",
    "lead",
    "lead_attempt",
    "script",
    "knowledge_article",
)

declare_profile2(
    "campaign",
    "campaign_list",
    "lead",
    "lead_attempt",
    "script",
    "knowledge_article",
)
