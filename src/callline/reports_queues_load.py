"""Queues-load reports: staffing depth, attainment, and penalty exposure.

Ratios are integer basis points (multiplication before division) and
ages are whole days from ``unixepoch`` differences, so every figure is
exact; ``:as_of`` is caller-supplied where a report ages records.
Effective staffing discounts planned agents by shrinkage per plan.
"""

from callline.reports_engine import report

report(
    "queue_staffing_depth_by_queue",
    "queues",
    "Approved future staffing depth per live queue",
    (
        "SELECT q.name AS queue, q.status AS status, COUNT(p.id) AS approved_future_plans, "
        "COALESCE(MIN((unixepoch(p.plan_date) - unixepoch(:as_of)) / 86400), -1) AS "
        "next_plan_days, COALESCE(SUM(p.required_agents), 0) AS required_total, "
        "COALESCE(SUM(p.planned_agents), 0) AS planned_total, COALESCE(SUM(p.planned_agents * "
        "(100 - p.shrinkage_pct) / 100), 0) AS effective_total, COALESCE(SUM(p.planned_agents * "
        "(100 - p.shrinkage_pct) / 100), 0) * 10000 / MAX(COALESCE(SUM(p.required_agents), 0), "
        "1) AS coverage_bp, COALESCE(SUM(p.shrinkage_pct), 0) * 10 / MAX(COUNT(p.id), 1) AS "
        "avg_shrinkage_x10, (SELECT COUNT(*) FROM staffing_plan d WHERE d.queue = q.id AND "
        "d.status = 'draft') AS draft_plans, (COUNT(p.id) = 0) AS missing_future_plan FROM "
        "queue q LEFT JOIN staffing_plan p ON p.queue = q.id AND p.status = 'approved' AND "
        "p.plan_date >= :as_of WHERE q.status != 'retired' GROUP BY q.id, q.name, q.status, "
        "q.priority ORDER BY missing_future_plan DESC, q.priority, q.name"
    ),
    alert=("missing_future_plan", 0),
)

report(
    "staffing_plan_horizon_bands",
    "queues",
    "Draft and approved staffing plans by horizon band",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('past', -100000, -1), ('0-7', 0, 7), ('8-30', 8, "
        "30), ('31+', 31, 100000)) SELECT b.band AS band, COUNT(p.id) AS plans, "
        "COALESCE(SUM(p.status = 'approved'), 0) AS approved, COALESCE(SUM(p.status = 'draft'), "
        "0) AS draft, COALESCE(SUM(p.required_agents), 0) AS required_agents, "
        "COALESCE(SUM(p.planned_agents), 0) AS planned_agents, COALESCE(SUM(p.planned_agents * "
        "(100 - p.shrinkage_pct) / 100), 0) AS effective_agents, COUNT(p.id) * 10000 / "
        "MAX((SELECT COUNT(*) FROM staffing_plan WHERE status IN ('approved', 'draft')), 1) AS "
        "share_bp, COALESCE(SUM(p.status = 'approved' AND p.plan_date < :as_of), 0) AS "
        "stale_approved FROM bands b LEFT JOIN staffing_plan p ON p.status IN ('approved', "
        "'draft') AND (unixepoch(p.plan_date) - unixepoch(:as_of)) / 86400 BETWEEN b.lo AND b.hi "
        "GROUP BY b.band, b.lo ORDER BY b.lo"
    ),
    alert=("stale_approved", 0),
)

report(
    "queue_answer_target_attainment",
    "queues",
    "Call waits against each queue answer target",
    (
        "SELECT q.name AS queue, q.target_answer_seconds AS target_answer_seconds, COUNT(*) AS "
        "calls, SUM(c.wait_seconds <= q.target_answer_seconds) AS within_target, "
        "SUM(c.wait_seconds > q.target_answer_seconds) AS over_target, SUM(c.wait_seconds > 2 * "
        "q.target_answer_seconds) AS over_double_target, SUM(c.wait_seconds) * 10 / COUNT(*) AS "
        "avg_wait_seconds_x10, MAX(c.wait_seconds) AS max_wait_seconds, SUM(c.wait_seconds <= "
        "q.target_answer_seconds) * 10000 / COUNT(*) AS within_bp FROM call c JOIN queue q ON "
        "q.id = c.queue GROUP BY q.id, q.name, q.target_answer_seconds ORDER BY within_bp, "
        "q.name"
    ),
    alert=("over_double_target", 0),
)

report(
    "sla_penalty_exposure_by_queue",
    "queues",
    "SLA penalty exposure from answered-within shortfall",
    (
        "WITH per_policy AS (SELECT q.name AS queue, p.name AS policy, p.answer_within_seconds "
        "AS answer_within_seconds, p.answer_pct AS answer_pct, p.penalty_per_point AS "
        "penalty_per_point, COUNT(c.id) AS calls, COALESCE(SUM(c.status = 'completed' AND "
        "c.wait_seconds <= p.answer_within_seconds), 0) AS answered_within FROM sla_policy p "
        "JOIN queue q ON q.id = p.queue LEFT JOIN call c ON c.queue = q.id WHERE p.status = "
        "'active' AND q.status != 'retired' GROUP BY q.id, q.name, p.id, p.name, "
        "p.answer_within_seconds, p.answer_pct, p.penalty_per_point) SELECT queue, policy, "
        "answer_within_seconds, answer_pct, penalty_per_point, calls, answered_within, "
        "answered_within * 10000 / MAX(calls, 1) AS actual_bp, CASE WHEN calls = 0 THEN 0 ELSE "
        "MAX(answer_pct - answered_within * 100 / calls, 0) END AS shortfall_points, CASE WHEN "
        "calls = 0 THEN 0 ELSE MAX(answer_pct - answered_within * 100 / calls, 0) END * "
        "penalty_per_point AS penalty_exposure FROM per_policy ORDER BY penalty_exposure DESC, "
        "queue"
    ),
    alert=("penalty_exposure", 0),
)

report(
    "callback_disposition_ageing_by_queue",
    "queues",
    "Completed callback dispositions ageing per queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS callback_calls, MAX((unixepoch(:as_of) - "
        "unixepoch(c.started_at)) / 86400) AS oldest_days, SUM((unixepoch(:as_of) - "
        "unixepoch(c.started_at)) / 86400) * 10 / COUNT(*) AS avg_age_days_x10, "
        "SUM((unixepoch(:as_of) - unixepoch(c.started_at)) / 86400 <= 7) AS within_7, "
        "SUM((unixepoch(:as_of) - unixepoch(c.started_at)) / 86400 > 14) AS over_14, "
        "SUM(d.name = 'Complaint') AS complaint_callbacks FROM call c JOIN queue q ON q.id = "
        "c.queue JOIN disposition d ON d.id = c.disposition WHERE c.status = 'completed' AND "
        "d.requires_callback = 1 GROUP BY q.id, q.name ORDER BY oldest_days DESC, q.name"
    ),
    alert=("over_14", 0),
)

report(
    "skill_level_supply_by_skill",
    "queues",
    "Agent level supply against the highest queue requirement",
    (
        "WITH demand AS (SELECT s.id AS skill_id, s.name AS skill, s.category AS category, "
        "COUNT(qs.id) AS assignments, COALESCE(MAX(qs.minimum_level), 0) AS max_required FROM "
        "skill s LEFT JOIN queue_skill qs ON qs.skill = s.id AND qs.status = 'active' WHERE "
        "s.status = 'active' GROUP BY s.id, s.name, s.category) SELECT d.skill AS skill, "
        "d.category AS category, d.assignments AS assignments, d.max_required AS max_required, "
        "COUNT(a.id) AS holders, COALESCE(SUM(a.level >= d.max_required), 0) AS "
        "agents_at_or_above_max, COALESCE(SUM(a.level < d.max_required), 0) AS "
        "agents_below_max, COALESCE(SUM(a.level), 0) * 10 / MAX(COUNT(a.id), 1) AS "
        "avg_holder_level_x10, COALESCE(SUM(a.certified_on IS NOT NULL), 0) AS cert_holders, "
        "(COALESCE(SUM(a.level >= d.max_required), 0) = 0 AND d.assignments > 0) AS shortfall "
        "FROM demand d LEFT JOIN agent_skill a ON a.skill = d.skill_id AND a.status = 'active' "
        "GROUP BY d.skill_id, d.skill, d.category, d.assignments, d.max_required ORDER BY "
        "shortfall DESC, d.max_required DESC, d.skill"
    ),
    alert=("shortfall", 0),
)

report(
    "queue_qualified_agent_depth",
    "queues",
    "Agents meeting every skill requirement per active queue",
    (
        "WITH per_queue AS (SELECT q.id AS queue_id, q.name AS queue, q.priority AS priority, "
        "COUNT(qs.id) AS skills_required, (SELECT COUNT(*) FROM agent ag WHERE ag.status = "
        "'active' AND NOT EXISTS (SELECT 1 FROM queue_skill need WHERE need.queue = q.id AND "
        "need.status = 'active' AND NOT EXISTS (SELECT 1 FROM agent_skill a WHERE a.agent = "
        "ag.id AND a.skill = need.skill AND a.status = 'active' AND a.level >= "
        "need.minimum_level))) AS qualified_agents, (SELECT COUNT(*) FROM agent WHERE status = "
        "'active') AS active_agents FROM queue q LEFT JOIN queue_skill qs ON qs.queue = q.id "
        "AND qs.status = 'active' WHERE q.status = 'active' GROUP BY q.id, q.name, q.priority) "
        "SELECT queue, priority, skills_required, qualified_agents, active_agents, "
        "qualified_agents * 10000 / MAX(active_agents, 1) AS depth_bp, (qualified_agents < 2) "
        "AS thin_depth FROM per_queue ORDER BY qualified_agents, priority, queue"
    ),
    alert=("thin_depth", 0),
)
