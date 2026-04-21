"""queues assurance actions, declared from entity specs."""

from callline.actions_assurance import declare_assurance_actions

declare_assurance_actions(
    "queue",
    "skill",
    "queue_skill",
    "sla_policy",
    "disposition",
    "wrapup_code",
)
