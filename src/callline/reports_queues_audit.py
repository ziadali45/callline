"""queues audit reports, declared from entity specs."""

from callline.reports_audit import declare_ageing, declare_audit

declare_audit(
    "queue",
    "skill",
    "queue_skill",
    "sla_policy",
    "disposition",
    "wrapup_code",
)

declare_ageing(
    "queue",
    "skill",
    "queue_skill",
    "sla_policy",
    "disposition",
    "wrapup_code",
)
