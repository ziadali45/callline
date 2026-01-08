"""Queues second review reports: channel, skill, and penalty views.

Skill linkage counts use correlated subqueries so queue rows never
fan out against queue-skill assignments.
"""

from callline.reports_engine import report

report(
    "queue_channel_priority_review",
    "queues",
    "Queues by channel and priority",
    (
        "SELECT channel, priority, COUNT(*) AS queues, SUM(status = 'active') AS "
        "active_queues, MIN(target_answer_seconds) AS fastest_target, "
        "MAX(target_answer_seconds) AS slowest_target FROM queue GROUP BY channel, "
        "priority ORDER BY channel, priority"
    ),
)

report(
    "skill_category_coverage_review",
    "queues",
    "Skills by category with queue coverage",
    (
        "SELECT s.category AS category, COUNT(*) AS skills, SUM(s.status = 'active') "
        "AS active_skills, SUM(s.certification_required) AS certified_skills, (SELECT "
        "COUNT(*) FROM queue_skill qs JOIN skill s2 ON s2.id = qs.skill WHERE "
        "s2.category = s.category AND qs.status = 'active') AS queue_links FROM skill "
        "s GROUP BY s.category ORDER BY s.category"
    ),
)

report(
    "sla_penalty_ceiling_review",
    "queues",
    "SLA penalty exposure per queue",
    (
        "SELECT q.code AS queue, COUNT(p.id) AS policies, SUM(p.status = 'active') AS "
        "active_policies, MIN(p.answer_pct) AS min_answer_pct, "
        "MAX(p.penalty_per_point) AS max_penalty, MIN(p.resolution_hours) AS "
        "fastest_resolution FROM queue q JOIN sla_policy p ON p.queue = q.id GROUP BY "
        "q.id ORDER BY max_penalty DESC, q.code"
    ),
    alert=("max_penalty", 2000),
)

report(
    "disposition_category_review",
    "queues",
    "Dispositions by category",
    (
        "SELECT category, COUNT(*) AS dispositions, SUM(status = 'active') AS active, "
        "SUM(requires_callback) AS callback_required, SUM(counts_as_sale) AS sales "
        "FROM disposition GROUP BY category ORDER BY category"
    ),
)

report(
    "wrapup_budget_ceiling_review",
    "queues",
    "Wrap-up code time budgets by category",
    (
        "SELECT category, COUNT(*) AS codes, SUM(status = 'active') AS active_codes, "
        "SUM(max_seconds) AS total_budget_seconds, SUM(max_seconds) / COUNT(*) AS "
        "avg_budget_seconds, MAX(max_seconds) AS largest_budget FROM wrapup_code "
        "GROUP BY category ORDER BY category"
    ),
)

report(
    "queue_overflow_target_review",
    "queues",
    "Overflow targets receiving queue spill",
    (
        "SELECT o.code AS overflow_queue, COUNT(q.id) AS source_queues, SUM(q.status "
        "= 'active') AS active_sources FROM queue o JOIN queue q ON q.overflow_queue "
        "= o.id GROUP BY o.id ORDER BY source_queues DESC, o.code"
    ),
)
