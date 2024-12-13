"""Report declarations: queues depth views.

Second-order queue views: channel priority load, skill category
load, queue-skill weight load, SLA strictness load, disposition
category mix, wrapup category load, queue skill depth, and client
queue depth. Shares are basis points.
"""

from callline.reports_engine import report

report(
    "queue_channel_priority_load",
    "queues",
    "Queues by channel and priority",
    (
        "SELECT channel, priority, COUNT(*) AS queues, SUM(status = 'active') AS active, "
        "SUM(target_answer_seconds) * 100 / COUNT(*) AS avg_target_x100 "
        "FROM queue GROUP BY channel, priority ORDER BY channel, priority"
    ),
)
report(
    "skill_category_load",
    "queues",
    "Skills by category",
    (
        "SELECT category, COUNT(*) AS skills, SUM(status = 'active') AS active, "
        "SUM(certification_required) AS certification_required "
        "FROM skill GROUP BY category ORDER BY category"
    ),
)
report(
    "queue_skill_weight_load",
    "queues",
    "Queue skills by minimum level",
    (
        "SELECT minimum_level, COUNT(*) AS requirements, SUM(weight) AS total_weight, "
        "SUM(status = 'active') AS active, COUNT(DISTINCT queue) AS queues, "
        "COUNT(DISTINCT skill) AS skills FROM queue_skill "
        "GROUP BY minimum_level ORDER BY minimum_level"
    ),
)
report(
    "sla_strictness_load",
    "queues",
    "SLA policies by answer target",
    (
        "SELECT answer_within_seconds, COUNT(*) AS policies, SUM(status = 'active') AS active, "
        "SUM(answer_pct) * 100 / COUNT(*) AS avg_answer_pct_x100, "
        "SUM(penalty_per_point) AS penalty_cents FROM sla_policy "
        "GROUP BY answer_within_seconds ORDER BY answer_within_seconds"
    ),
)
report(
    "disposition_category_mix",
    "queues",
    "Dispositions by category",
    (
        "SELECT category, COUNT(*) AS dispositions, SUM(requires_callback) AS requires_callback, "
        "SUM(counts_as_sale) AS counts_as_sale, SUM(status = 'active') AS active "
        "FROM disposition GROUP BY category ORDER BY category"
    ),
)
report(
    "wrapup_category_load",
    "queues",
    "Wrapup codes by category",
    (
        "SELECT category, COUNT(*) AS codes, SUM(max_seconds) AS max_seconds_total, "
        "MAX(max_seconds) AS max_seconds, SUM(status = 'active') AS active "
        "FROM wrapup_code GROUP BY category ORDER BY category"
    ),
)
report(
    "queue_skill_depth_view",
    "queues",
    "Skill depth by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS requirements, SUM(s.weight) AS total_weight, "
        "MAX(s.minimum_level) AS max_minimum_level, SUM(s.status = 'active') AS active "
        "FROM queue_skill s JOIN queue q ON q.id = s.queue "
        "GROUP BY q.name ORDER BY q.name"
    ),
)
report(
    "client_queue_depth",
    "queues",
    "Queue depth by client",
    (
        "SELECT c.name AS client, COUNT(*) AS queues, SUM(q.status = 'active') AS active, "
        "COUNT(DISTINCT q.channel) AS channels, MIN(q.target_answer_seconds) AS fastest_target "
        "FROM queue q JOIN client c ON c.id = q.client GROUP BY c.name ORDER BY c.name"
    ),
)
