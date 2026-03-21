"""people control actions, declared from entity specs."""

from callline.actions_control import declare_control_actions

declare_control_actions(
    "agent",
    "team",
    "team_member",
    "agent_skill",
    "shift_pattern",
    "roster_entry",
)
