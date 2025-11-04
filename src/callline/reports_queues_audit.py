"""queues audit reports, declared from entity specs."""

from callline.reports_audit import declare_ageing, declare_audit, declare_trend
from callline.reports_profile import declare_profile
from callline.reports_profile2 import declare_profile2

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

declare_trend(
    "queue",
    "skill",
    "queue_skill",
    "sla_policy",
    "disposition",
    "wrapup_code",
)

declare_profile(
    "queue",
    "skill",
    "queue_skill",
    "sla_policy",
    "disposition",
    "wrapup_code",
)

declare_profile2(
    "queue",
    "skill",
    "queue_skill",
    "sla_policy",
    "disposition",
    "wrapup_code",
)
