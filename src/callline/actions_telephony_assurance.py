"""telephony assurance actions, declared from entity specs."""

from callline.actions_assurance import declare_assurance_actions

declare_assurance_actions(
    "trunk",
    "extension",
    "ivr_flow",
    "ivr_node",
    "recording",
    "retention_policy",
)
