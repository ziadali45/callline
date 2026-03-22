"""queues control reports, declared from entity specs."""

from callline.reports_control import declare_control_reports

declare_control_reports(
    "queue",
    "skill",
    "queue_skill",
    "sla_policy",
    "disposition",
    "wrapup_code",
)
