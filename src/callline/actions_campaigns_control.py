"""campaigns control actions, declared from entity specs."""

from callline.actions_control import declare_control_actions

declare_control_actions(
    "campaign",
    "campaign_list",
    "lead",
    "lead_attempt",
    "script",
    "knowledge_article",
)
