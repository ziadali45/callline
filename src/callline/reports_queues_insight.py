"""Report declarations: queues insight depth.

Second-order queue views: client/channel priority, skill category
supply, SLA strictness, disposition and wrapup category shape,
overflow targets, and per-queue configuration depth. Shares are
integer basis points; money stays in cents.
"""

from callline.reports_engine import report

report(
    "queue_client_channel_priority",
    "queues",
    "Queues by client, channel, and priority band",
    (
        "SELECT c.name AS client, q.channel AS channel, "
        "CASE WHEN q.priority <= 3 THEN 'high' WHEN q.priority <= 6 THEN 'medium' "
        "ELSE 'low' END AS priority_band, COUNT(*) AS queues, "
        "SUM(q.status = 'active') AS active_queues, SUM(q.status = 'paused') AS paused_queues, "
        "SUM(q.status = 'planned') AS planned_queues, "
        "SUM(q.target_answer_seconds) * 100 / COUNT(*) AS avg_target_x100, "
        "SUM(q.overflow_queue IS NOT NULL) AS with_overflow "
        "FROM queue q JOIN client c ON c.id = q.client "
        "GROUP BY c.name, q.channel, priority_band ORDER BY c.name, q.channel, priority_band"
    ),
    alert=("paused_queues", 1),
)

report(
    "skill_category_supply",
    "queues",
    "Skill supply and certification by category",
    (
        "SELECT s.category AS category, COUNT(DISTINCT s.id) AS skills, "
        "COUNT(DISTINCT CASE WHEN s.status = 'active' THEN s.id END) AS active_skills, "
        "COUNT(DISTINCT CASE WHEN s.certification_required = 1 THEN s.id END) "
        "AS certification_skills, COUNT(k.id) AS holders, "
        "COALESCE(SUM(k.status = 'active'), 0) AS active_holders, "
        "COALESCE(SUM(k.status = 'active' AND k.level >= 4), 0) AS expert_holders, "
        "COALESCE(SUM(k.level), 0) * 100 / MAX(COUNT(k.id), 1) AS avg_level_x100 "
        "FROM skill s LEFT JOIN agent_skill k ON k.skill = s.id "
        "GROUP BY s.category ORDER BY s.category"
    ),
    alert=("active_skills", 5),
)

report(
    "sla_policy_strictness_by_queue",
    "queues",
    "SLA policy strictness and penalty by queue",
    (
        "SELECT q.name AS queue, COUNT(p.id) AS policies, "
        "COALESCE(SUM(p.status = 'active'), 0) AS active_policies, "
        "COALESCE(SUM(p.status = 'draft'), 0) AS draft_policies, "
        "COALESCE(SUM(p.status = 'superseded'), 0) AS superseded_policies, "
        "MIN(p.answer_within_seconds) AS fastest_answer_seconds, "
        "MAX(p.answer_pct) AS highest_answer_pct, "
        "MIN(p.resolution_hours) AS shortest_resolution_hours, "
        "COALESCE(SUM(CASE WHEN p.status = 'active' THEN p.penalty_per_point ELSE 0 END), 0) "
        "AS active_penalty_cents FROM queue q LEFT JOIN sla_policy p ON p.queue = q.id "
        "GROUP BY q.name ORDER BY q.name"
    ),
    alert=("draft_policies", 1),
)

report(
    "disposition_category_flags",
    "queues",
    "Disposition flags by category",
    (
        "SELECT category, COUNT(*) AS dispositions, SUM(status = 'active') AS active, "
        "SUM(status = 'retired') AS retired, SUM(requires_callback) AS requires_callback, "
        "SUM(counts_as_sale) AS counts_as_sale, "
        "SUM(requires_callback AND counts_as_sale) AS callback_and_sale, "
        "SUM(status = 'active') * 10000 / COUNT(*) AS active_bp "
        "FROM disposition GROUP BY category ORDER BY category"
    ),
    alert=("retired", 2),
)

report(
    "wrapup_category_limits",
    "queues",
    "Wrapup code limits by category",
    (
        "SELECT category, COUNT(*) AS codes, SUM(status = 'active') AS active_codes, "
        "SUM(status = 'retired') AS retired_codes, MIN(max_seconds) AS min_max_seconds, "
        "MAX(max_seconds) AS max_max_seconds, "
        "SUM(max_seconds) * 100 / COUNT(*) AS avg_max_x100, "
        "SUM(max_seconds <= 30) AS tight_codes FROM wrapup_code "
        "GROUP BY category ORDER BY category"
    ),
    alert=("tight_codes", 3),
)

report(
    "overflow_target_load",
    "queues",
    "Overflow target load by receiving queue",
    (
        "SELECT target.name AS overflow_queue, target.status AS target_status, "
        "COUNT(source.id) AS source_queues, "
        "COALESCE(SUM(source.status = 'active'), 0) AS active_sources, "
        "COALESCE(SUM(source.status = 'paused'), 0) AS paused_sources, "
        "COALESCE(SUM(source.priority), 0) AS priority_total, "
        "MIN(source.priority) AS highest_priority "
        "FROM queue target LEFT JOIN queue source ON source.overflow_queue = target.id "
        "GROUP BY target.name, target.status HAVING COUNT(source.id) > 0 "
        "ORDER BY source_queues DESC, overflow_queue"
    ),
    alert=("paused_sources", 1),
)

report(
    "queue_configuration_depth",
    "queues",
    "Configuration depth by queue",
    (
        "SELECT q.name AS queue, q.channel AS channel, q.status AS queue_status, "
        "q.priority AS priority, "
        "(SELECT COUNT(*) FROM queue_skill k WHERE k.queue = q.id "
        "AND k.status = 'active') AS active_skills, "
        "(SELECT COALESCE(SUM(k.weight), 0) FROM queue_skill k WHERE k.queue = q.id "
        "AND k.status = 'active') AS skill_weight, "
        "(SELECT COUNT(*) FROM sla_policy p WHERE p.queue = q.id "
        "AND p.status = 'active') AS active_sla_policies, "
        "(SELECT COUNT(*) FROM team t WHERE t.queue = q.id "
        "AND t.status = 'active') AS active_teams, "
        "(SELECT COUNT(*) FROM ivr_flow f WHERE f.queue = q.id "
        "AND f.status = 'live') AS live_ivr_flows, "
        "(SELECT COUNT(*) FROM extension e WHERE e.queue = q.id "
        "AND e.status = 'assigned') AS assigned_extensions "
        "FROM queue q ORDER BY q.priority, q.name"
    ),
    alert=("active_skills", 5),
)

report(
    "queue_skill_weight_bands",
    "queues",
    "Queue skill requirements by weight band",
    (
        "SELECT CASE WHEN weight < 25 THEN 'under_25' WHEN weight < 50 THEN '25_49' "
        "WHEN weight < 75 THEN '50_74' ELSE '75_plus' END AS weight_band, "
        "COUNT(*) AS requirements, SUM(status = 'active') AS active_requirements, "
        "SUM(status = 'retired') AS retired_requirements, "
        "SUM(minimum_level) * 100 / COUNT(*) AS avg_minimum_x100, "
        "COUNT(DISTINCT queue) AS queues, COUNT(DISTINCT skill) AS skills "
        "FROM queue_skill GROUP BY weight_band ORDER BY MIN(weight)"
    ),
    alert=("retired_requirements", 2),
)
