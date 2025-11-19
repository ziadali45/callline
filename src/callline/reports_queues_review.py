"""Queues review reports: skill coverage, SLA tightness, outcomes.

Coverage counts distinct agents whose active skill level meets each
queue requirement; outcome totals join calls once per disposition so
counts cannot fan out.
"""

from callline.reports_engine import report

report(
    "queue_skill_coverage_review",
    "queues",
    "Required skills and qualified agents per queue",
    (
        "SELECT q.code AS queue, q.name AS name, q.status AS status, COUNT(DISTINCT "
        "qs.id) AS required_skills, COALESCE(MAX(qs.minimum_level), 0) AS "
        "highest_minimum, COALESCE(SUM(qs.weight), 0) AS total_weight, (SELECT "
        "COUNT(DISTINCT a.agent) FROM queue_skill qs2 JOIN agent_skill a ON a.skill = "
        "qs2.skill AND a.status = 'active' AND a.level >= qs2.minimum_level WHERE "
        "qs2.queue = q.id AND qs2.status = 'active') AS qualified_agents FROM queue q "
        "LEFT JOIN queue_skill qs ON qs.queue = q.id AND qs.status = 'active' GROUP "
        "BY q.id ORDER BY q.code"
    ),
)

report(
    "sla_policy_tightness_review",
    "queues",
    "Active SLA policy tightness per queue",
    (
        "SELECT q.code AS queue, COUNT(p.id) AS policies, COALESCE(SUM(p.status = "
        "'active'), 0) AS active_policies, MIN(CASE WHEN p.status = 'active' THEN "
        "p.answer_within_seconds END) AS tightest_answer_seconds, MAX(CASE WHEN "
        "p.status = 'active' THEN p.answer_pct END) AS highest_answer_pct, MIN(CASE "
        "WHEN p.status = 'active' THEN p.resolution_hours END) AS "
        "tightest_resolution_hours, MAX(CASE WHEN p.status = 'active' THEN "
        "p.penalty_per_point END) AS highest_penalty FROM queue q LEFT JOIN "
        "sla_policy p ON p.queue = q.id GROUP BY q.id ORDER BY q.code"
    ),
)

report(
    "queue_channel_load_review",
    "queues",
    "Queue load shape by channel",
    (
        "SELECT channel, COUNT(*) AS queues, SUM(status = 'active') AS active_queues, "
        "SUM(priority) AS priority_total, MIN(target_answer_seconds) AS "
        "fastest_target, MAX(target_answer_seconds) AS slowest_target, "
        "SUM(overflow_queue IS NOT NULL) AS overflow_links FROM queue GROUP BY "
        "channel ORDER BY channel"
    ),
)

report(
    "disposition_outcome_review",
    "queues",
    "Disposition outcomes with completed-call totals",
    (
        "SELECT d.category AS category, COUNT(DISTINCT d.id) AS dispositions, "
        "SUM(d.requires_callback) AS callback_required, SUM(d.counts_as_sale) AS "
        "sale_counted, (SELECT COUNT(*) FROM call c JOIN disposition d2 ON d2.id = "
        "c.disposition WHERE d2.category = d.category) AS calls, (SELECT COUNT(*) "
        "FROM call c JOIN disposition d2 ON d2.id = c.disposition WHERE d2.category = "
        "d.category AND c.status = 'completed') AS completed_calls, (SELECT "
        "COALESCE(SUM(c.talk_seconds), 0) FROM call c JOIN disposition d2 ON d2.id = "
        "c.disposition WHERE d2.category = d.category AND c.status = 'completed') AS "
        "talk_seconds FROM disposition d GROUP BY d.category ORDER BY d.category"
    ),
)

report(
    "wrapup_code_budget_review",
    "queues",
    "Wrap-up code budgets by category",
    (
        "SELECT category, COUNT(*) AS codes, SUM(status = 'active') AS active_codes, "
        "SUM(max_seconds) AS budget_seconds, MAX(max_seconds) AS longest_budget, "
        "MIN(max_seconds) AS shortest_budget FROM wrapup_code GROUP BY category ORDER "
        "BY category"
    ),
)

report(
    "skill_certification_gap_review",
    "queues",
    "Skill certification and queue-link gaps",
    (
        "SELECT s.code AS skill, s.name AS name, s.category AS category, "
        "s.certification_required AS certification_required, (SELECT COUNT(*) FROM "
        "queue_skill qs WHERE qs.skill = s.id AND qs.status = 'active') AS "
        "queue_links, (SELECT COUNT(*) FROM agent_skill a WHERE a.skill = s.id AND "
        "a.status = 'active') AS active_agents, (SELECT COUNT(*) FROM agent_skill a "
        "WHERE a.skill = s.id AND a.status = 'expired') AS expired_agents, (SELECT "
        "COALESCE(MAX(a.level), 0) FROM agent_skill a WHERE a.skill = s.id AND "
        "a.status = 'active') AS highest_level FROM skill s ORDER BY s.code"
    ),
)

report(
    "queue_overflow_chain_review",
    "queues",
    "Overflow chains with priority and channel comparison",
    (
        "SELECT q.code AS queue, o.code AS overflow_queue, q.channel AS channel, "
        "o.channel AS overflow_channel, q.priority AS priority, o.priority AS "
        "overflow_priority, o.priority - q.priority AS priority_gap, (q.channel = "
        "o.channel) AS same_channel FROM queue q JOIN queue o ON o.id = "
        "q.overflow_queue ORDER BY q.code"
    ),
)

report(
    "sla_penalty_exposure_review",
    "queues",
    "SLA penalty exposure against queue answer targets",
    (
        "SELECT q.code AS queue, q.target_answer_seconds AS target_seconds, "
        "p.answer_within_seconds AS policy_seconds, q.target_answer_seconds - "
        "p.answer_within_seconds AS target_gap, p.answer_pct AS answer_pct, "
        "p.penalty_per_point AS penalty_per_point, p.penalty_per_point * (100 - "
        "p.answer_pct) AS max_penalty FROM queue q JOIN sla_policy p ON p.queue = "
        "q.id AND p.status = 'active' ORDER BY max_penalty DESC, q.code"
    ),
    alert=("max_penalty", 10000),
)
