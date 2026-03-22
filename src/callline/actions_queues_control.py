"""queues control actions, declared from entity specs."""

from callline.actions_control import declare_control_actions

declare_control_actions(
    "queue",
    "skill",
    "queue_skill",
    "sla_policy",
    "disposition",
    "wrapup_code",
)
