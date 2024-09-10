"""Queues-desk reports: skill gaps, SLA coverage, outcome mix, staffing depth.

Ratios are integer basis points (multiplication before division) and
ages are whole days from ``unixepoch`` differences, so every figure is
exact; ``:as_of`` is caller-supplied where a report ages records. A
skill requirement is uncovered when no active agent_skill reaches the
queue_skill minimum level.
"""

from callline.reports_engine import report

report(
    "queue_skill_gap_by_queue",
    "queues",
    "Skill coverage gaps per active queue",
    (
        "SELECT q.name AS queue, q.channel AS channel, q.priority AS priority, "
        "COUNT(qs.id) AS skills_required, COALESCE(SUM(s.certification_required = 1), 0) AS "
        "cert_skills, COALESCE(SUM(qs.weight), 0) AS total_weight, "
        "COALESCE(SUM(qs.minimum_level), 0) * 10 / MAX(COUNT(qs.id), 1) AS avg_min_level_x10, "
        "COALESCE(MAX(qs.minimum_level), 0) AS max_min_level, COALESCE(SUM(qs.id IS NOT NULL "
        "AND NOT EXISTS (SELECT 1 FROM agent_skill a WHERE a.skill = qs.skill AND a.status = "
        "'active' AND a.level >= qs.minimum_level)), 0) AS uncovered_skills, (COUNT(qs.id) - "
        "COALESCE(SUM(qs.id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM agent_skill a WHERE "
        "a.skill = qs.skill AND a.status = 'active' AND a.level >= qs.minimum_level)), 0)) * "
        "10000 / MAX(COUNT(qs.id), 1) AS coverage_bp FROM queue q LEFT JOIN queue_skill qs ON "
        "qs.queue = q.id AND qs.status = 'active' LEFT JOIN skill s ON s.id = qs.skill AND "
        "s.status = 'active' WHERE q.status = 'active' GROUP BY q.id, q.name, q.channel, "
        "q.priority ORDER BY uncovered_skills DESC, q.priority, q.name"
    ),
    alert=("uncovered_skills", 0),
)

report(
    "skill_demand_by_category",
    "queues",
    "Skill demand and uncovered assignments by category",
    (
        "SELECT s.category AS category, COUNT(DISTINCT s.id) AS skills, "
        "COUNT(DISTINCT CASE WHEN s.certification_required = 1 THEN s.id END) AS cert_required, "
        "COUNT(DISTINCT qs.queue) AS queues_using, COUNT(qs.id) AS assignments, "
        "COALESCE(SUM(qs.weight), 0) AS total_weight, COALESCE(SUM(qs.minimum_level), 0) * 10 / "
        "MAX(COUNT(qs.id), 1) AS avg_min_level_x10, COALESCE(SUM(qs.id IS NOT NULL AND NOT "
        "EXISTS (SELECT 1 FROM agent_skill a WHERE a.skill = qs.skill AND a.status = 'active' "
        "AND a.level >= qs.minimum_level)), 0) AS uncovered_assignments, "
        "COALESCE(SUM(qs.weight), 0) * 10000 / MAX((SELECT SUM(w.weight) FROM queue_skill w "
        "JOIN skill k ON k.id = w.skill WHERE w.status = 'active' AND k.status = 'active'), 1) "
        "AS demand_share_bp FROM skill s LEFT JOIN queue_skill qs ON qs.skill = s.id AND "
        "qs.status = 'active' WHERE s.status = 'active' GROUP BY s.category ORDER BY "
        "uncovered_assignments DESC, total_weight DESC, s.category"
    ),
    alert=("uncovered_assignments", 0),
)
