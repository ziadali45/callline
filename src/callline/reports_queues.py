"""Report declarations: queues."""

from callline.reports_engine import declare
from callline.specs import ReportSpec

declare(
    ReportSpec(
        name="queues_by_channel",
        group="queues",
        title="Queues by channel",
        sql=(
            "SELECT channel, COUNT(*) AS queues FROM queue WHERE status = 'active' "
            "GROUP BY channel ORDER BY channel "
        ),
    )
)

declare(
    ReportSpec(
        name="queue_skill_coverage",
        group="queues",
        title="Skill coverage per queue",
        sql=(
            "SELECT q.name AS queue, COUNT(qs.id) AS skills, AVG(qs.minimum_level) AS "
            "avg_min_level FROM queue q LEFT JOIN queue_skill qs ON qs.queue = q.id "
            "AND qs.status = 'active' GROUP BY q.name ORDER BY skills DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="sla_targets",
        group="queues",
        title="SLA targets by queue",
        sql=(
            "SELECT q.name AS queue, s.answer_within_seconds, s.answer_pct, "
            "s.resolution_hours FROM sla_policy s JOIN queue q ON q.id = s.queue "
            "WHERE s.status = 'active' ORDER BY s.answer_pct DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="disposition_mix",
        group="queues",
        title="Call disposition mix",
        sql=(
            "SELECT d.name AS disposition, COUNT(c.id) AS calls FROM disposition d "
            "LEFT JOIN call c ON c.disposition = d.id GROUP BY d.name ORDER BY calls "
            "DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="wrapup_limits",
        group="queues",
        title="Wrap-up codes by time limit",
        sql=(
            "SELECT category, COUNT(*) AS codes, MAX(max_seconds) AS max_seconds FROM "
            "wrapup_code WHERE status = 'active' GROUP BY category ORDER BY category "
        ),
    )
)

declare(
    ReportSpec(
        name="skills_requiring_certification",
        group="queues",
        title="Skills requiring certification",
        sql=(
            "SELECT name, category FROM skill WHERE certification_required = 1 AND "
            "status = 'active' ORDER BY name "
        ),
    )
)

declare(
    ReportSpec(
        name="queue_priority_load",
        group="queues",
        title="Queues by priority",
        sql=(
            "SELECT priority, COUNT(*) AS queues FROM queue WHERE status = 'active' "
            "GROUP BY priority ORDER BY priority "
        ),
    )
)

declare(
    ReportSpec(
        name="overflow_chains",
        group="queues",
        title="Queues with overflow targets",
        sql=(
            "SELECT q.name AS queue, o.name AS overflow_to FROM queue q JOIN queue o "
            "ON o.id = q.overflow_queue ORDER BY q.name "
        ),
    )
)

declare(
    ReportSpec(
        name="sla_breaches_by_queue",
        group="queues",
        title="Queues whose snapshots miss target",
        sql=(
            "SELECT q.name AS queue, COUNT(*) AS snapshots FROM service_snapshot "
            "s JOIN queue q ON q.id = s.queue JOIN sla_policy p ON p.queue = q.id "
            "WHERE s.offered > 0 AND (s.answered * 100 / s.offered) < "
            "p.answer_pct GROUP BY q.name ORDER BY snapshots DESC "
        ),
        alert_column="snapshots",
        alert_above=3,
    )
)

declare(
    ReportSpec(
        name="dispositions_by_category",
        group="queues",
        title="Dispositions by category",
        sql=(
            "SELECT category, COUNT(*) AS dispositions, SUM(counts_as_sale) AS "
            "sales_dispositions FROM disposition WHERE status = 'active' GROUP BY "
            "category ORDER BY dispositions DESC "
        ),
    )
)
