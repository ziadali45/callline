"""queues dependent and parent-context audit reports, derived."""

from callline.reports_dependents import declare_dependents, declare_parent_context

declare_dependents(
    "queue",
    "skill",
    "disposition",
)

declare_parent_context(
    "queue",
    "queue_skill",
    "sla_policy",
)
