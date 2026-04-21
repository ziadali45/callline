"""telephony control actions, declared from entity specs."""

from callline.actions_control import declare_control_actions

declare_control_actions(
    "trunk",
    "extension",
    "ivr_flow",
    "ivr_node",
    "recording",
    "retention_policy",
)
