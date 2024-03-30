"""Report declarations: queues."""

from callline.reports_engine import report

report(
    "queues_by_channel",
    "queues",
    "Queues by channel",
    (
        "SELECT channel, COUNT(*) AS queues FROM queue WHERE status = 'active' "
        "GROUP BY channel ORDER BY channel "
    ),
)

report(
    "queue_skill_coverage",
    "queues",
    "Skill coverage per queue",
    (
        "SELECT q.name AS queue, COUNT(qs.id) AS skills, AVG(qs.minimum_level) AS "
        "avg_min_level FROM queue q LEFT JOIN queue_skill qs ON qs.queue = q.id AND "
        "qs.status = 'active' GROUP BY q.name ORDER BY skills DESC "
    ),
)

report(
    "sla_targets",
    "queues",
    "SLA targets by queue",
    (
        "SELECT q.name AS queue, s.answer_within_seconds, s.answer_pct, "
        "s.resolution_hours FROM sla_policy s JOIN queue q ON q.id = s.queue WHERE "
        "s.status = 'active' ORDER BY s.answer_pct DESC "
    ),
)

report(
    "disposition_mix",
    "queues",
    "Call disposition mix",
    (
        "SELECT d.name AS disposition, COUNT(c.id) AS calls FROM disposition d LEFT "
        "JOIN call c ON c.disposition = d.id GROUP BY d.name ORDER BY calls DESC "
    ),
)

report(
    "wrapup_limits",
    "queues",
    "Wrap-up codes by time limit",
    (
        "SELECT category, COUNT(*) AS codes, MAX(max_seconds) AS max_seconds FROM "
        "wrapup_code WHERE status = 'active' GROUP BY category ORDER BY category "
    ),
)

report(
    "skills_requiring_certification",
    "queues",
    "Skills requiring certification",
    (
        "SELECT name, category FROM skill WHERE certification_required = 1 AND "
        "status = 'active' ORDER BY name "
    ),
)

report(
    "queue_priority_load",
    "queues",
    "Queues by priority",
    (
        "SELECT priority, COUNT(*) AS queues FROM queue WHERE status = 'active' "
        "GROUP BY priority ORDER BY priority "
    ),
)

report(
    "overflow_chains",
    "queues",
    "Queues with overflow targets",
    (
        "SELECT q.name AS queue, o.name AS overflow_to FROM queue q JOIN queue o ON "
        "o.id = q.overflow_queue ORDER BY q.name "
    ),
)

report(
    "sla_breaches_by_queue",
    "queues",
    "Queues whose snapshots miss target",
    (
        "SELECT q.name AS queue, COUNT(*) AS snapshots FROM service_snapshot s JOIN "
        "queue q ON q.id = s.queue JOIN sla_policy p ON p.queue = q.id WHERE "
        "s.offered > 0 AND (s.answered * 100 / s.offered) < p.answer_pct GROUP BY "
        "q.name ORDER BY snapshots DESC "
    ),
    alert=("snapshots", 3),
)

report(
    "dispositions_by_category",
    "queues",
    "Dispositions by category",
    (
        "SELECT category, COUNT(*) AS dispositions, SUM(counts_as_sale) AS "
        "sales_dispositions FROM disposition WHERE status = 'active' GROUP BY "
        "category ORDER BY dispositions DESC "
    ),
)
