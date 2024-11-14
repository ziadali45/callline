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

report(
    "queue_sla_coverage_by_queue",
    "queues",
    "Active SLA policy coverage per live queue",
    (
        "SELECT q.name AS queue, q.status AS status, q.channel AS channel, q.priority AS "
        "priority, q.target_answer_seconds AS target_answer_seconds, COALESCE(SUM(p.status = "
        "'active'), 0) AS active_policies, COALESCE(SUM(p.status = 'draft'), 0) AS "
        "draft_policies, COALESCE(MIN(CASE WHEN p.status = 'active' THEN "
        "p.answer_within_seconds END), 0) AS strictest_within_seconds, COALESCE(MAX(CASE WHEN "
        "p.status = 'active' THEN p.answer_pct END), 0) AS best_answer_pct, COALESCE(MAX(CASE "
        "WHEN p.status = 'active' THEN p.resolution_hours END), 0) AS longest_resolution_hours, "
        "COALESCE(SUM(CASE WHEN p.status = 'active' THEN p.penalty_per_point ELSE 0 END), 0) AS "
        "penalty_per_point_total, (COALESCE(SUM(p.status = 'active'), 0) = 0) AS "
        "missing_active_policy FROM queue q LEFT JOIN sla_policy p ON p.queue = q.id AND "
        "p.status IN ('active', 'draft') WHERE q.status != 'retired' GROUP BY q.id, q.name, "
        "q.status, q.channel, q.priority, q.target_answer_seconds ORDER BY "
        "missing_active_policy DESC, q.priority, q.name"
    ),
    alert=("missing_active_policy", 0),
)

report(
    "sla_policy_strictness_by_channel",
    "queues",
    "Active SLA strictness against queue targets by channel",
    (
        "SELECT q.channel AS channel, COUNT(DISTINCT q.id) AS queues_with_policy, COUNT(*) AS "
        "active_policies, SUM(p.answer_within_seconds) * 10 / COUNT(*) AS avg_within_seconds_x10, "
        "MIN(p.answer_within_seconds) AS min_within_seconds, SUM(p.answer_pct) * 10 / COUNT(*) "
        "AS avg_answer_pct_x10, MAX(p.penalty_per_point) AS max_penalty_per_point, "
        "SUM(p.penalty_per_point) AS total_penalty_per_point, SUM(p.answer_within_seconds < "
        "q.target_answer_seconds) AS tighter_than_target, SUM(p.answer_within_seconds > "
        "q.target_answer_seconds) AS looser_than_target FROM sla_policy p JOIN queue q ON q.id "
        "= p.queue WHERE p.status = 'active' AND q.status != 'retired' GROUP BY q.channel "
        "ORDER BY looser_than_target DESC, q.channel"
    ),
    alert=("looser_than_target", 0),
)

report(
    "queue_outcome_mix_by_queue",
    "queues",
    "Call outcome mix per queue with calls",
    (
        "SELECT q.name AS queue, q.status AS status, q.channel AS channel, COUNT(*) AS calls, "
        "SUM(c.status = 'completed') AS completed, SUM(c.status = 'abandoned') AS abandoned, "
        "SUM(c.status = 'ringing') AS ringing, COALESCE(SUM(d.counts_as_sale = 1), 0) AS "
        "sale_calls, COALESCE(SUM(d.requires_callback = 1), 0) AS callback_calls, "
        "COALESCE(SUM(d.name = 'Complaint'), 0) AS complaint_calls, SUM(c.wait_seconds) * 10 / "
        "COUNT(*) AS avg_wait_seconds_x10, COALESCE(SUM(CASE WHEN c.status = 'completed' THEN "
        "c.talk_seconds END), 0) * 10 / MAX(SUM(c.status = 'completed'), 1) AS "
        "avg_talk_seconds_x10, SUM(c.status = 'abandoned') * 10000 / COUNT(*) AS abandon_bp, "
        "SUM(c.status IN ('queued','ringing','answered')) AS in_flight, "
        "SUM(c.status = 'completed') * 10000 / COUNT(*) AS completed_bp, "
        "SUM(c.agent IS NULL) AS unassigned, SUM(c.disposition IS NOT NULL) AS dispositioned "
        "FROM call c JOIN queue q ON q.id = c.queue LEFT JOIN disposition d ON d.id = "
        "c.disposition GROUP BY q.id, q.name, q.status, q.channel ORDER BY abandon_bp DESC, "
        "calls DESC, q.name"
    ),
    alert=("abandon_bp", 1000),
)

report(
    "disposition_outcome_by_category",
    "queues",
    "Disposition outcomes and call share by category",
    (
        "SELECT d.category AS category, COUNT(DISTINCT d.id) AS dispositions, COUNT(DISTINCT "
        "CASE WHEN d.status = 'active' THEN d.id END) AS active_dispositions, COUNT(DISTINCT "
        "CASE WHEN d.status = 'retired' THEN d.id END) AS retired_dispositions, COUNT(DISTINCT "
        "CASE WHEN d.counts_as_sale = 1 THEN d.id END) AS sale_dispositions, COUNT(DISTINCT "
        "CASE WHEN d.requires_callback = 1 THEN d.id END) AS callback_dispositions, COUNT(c.id) "
        "AS calls, COALESCE(SUM(c.status = 'completed'), 0) AS completed_calls, "
        "COALESCE(SUM(c.talk_seconds), 0) * 10 / MAX(COUNT(c.id), 1) AS avg_talk_seconds_x10, "
        "COUNT(c.id) * 10000 / MAX((SELECT COUNT(*) FROM call WHERE disposition IS NOT NULL), 1) "
        "AS call_share_bp FROM disposition d LEFT JOIN call c ON c.disposition = d.id GROUP BY "
        "d.category ORDER BY calls DESC, d.category"
    ),
    alert=("retired_dispositions", 0),
)

report(
    "wrapup_overrun_by_queue",
    "queues",
    "Completed-call wrap-up overruns per queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS completed_calls, SUM(c.wrapup_seconds) * 10 / "
        "COUNT(*) AS avg_wrapup_seconds_x10, MAX(c.wrapup_seconds) AS max_wrapup_seconds, "
        "SUM(c.wrapup_seconds > 60) AS over_60, SUM(c.wrapup_seconds > 120) AS over_120, "
        "SUM(c.wrapup_seconds > 60) * 10000 / COUNT(*) AS over_60_bp, SUM(c.wrapup_seconds) AS "
        "total_wrapup_seconds, SUM(c.wrapup_seconds) * 10000 / MAX(SUM(c.talk_seconds + "
        "c.wrapup_seconds), 1) AS wrapup_share_of_handle_bp FROM call c JOIN queue q ON q.id = "
        "c.queue WHERE c.status = 'completed' GROUP BY q.id, q.name ORDER BY over_120 DESC, "
        "avg_wrapup_seconds_x10 DESC, q.name"
    ),
    alert=("over_120", 0),
)

report(
    "wrapup_code_span_by_category",
    "queues",
    "Wrap-up code time-limit span by category",
    (
        "SELECT category, COUNT(*) AS codes, SUM(status = 'active') AS active_codes, "
        "SUM(status = 'retired') AS retired_codes, MIN(max_seconds) AS min_max_seconds, "
        "SUM(max_seconds) * 10 / COUNT(*) AS avg_max_seconds_x10, MAX(max_seconds) AS "
        "max_max_seconds, SUM(status = 'active' AND max_seconds <= 45) AS tight_codes, "
        "SUM(status = 'active') * 10000 / MAX((SELECT COUNT(*) FROM wrapup_code WHERE status = "
        "'active'), 1) AS active_share_bp FROM wrapup_code GROUP BY category ORDER BY "
        "retired_codes DESC, category"
    ),
    alert=("retired_codes", 0),
)

report(
    "overflow_depth_by_queue",
    "queues",
    "Overflow chain depth and terminal queue per live queue",
    (
        "SELECT q.name AS queue, q.status AS status, q.priority AS priority, o.name AS "
        "overflow_to, o.status AS overflow_status, 1 + (o.overflow_queue IS NOT NULL) + "
        "(o2.overflow_queue IS NOT NULL) AS chain_depth, COALESCE(o3.name, o2.name, o.name) AS "
        "terminal_queue, (SELECT COUNT(*) FROM queue i WHERE i.overflow_queue = q.id AND "
        "i.status != 'retired') AS inbound_overflow_queues, (o.status != 'active') AS "
        "overflow_to_inactive FROM queue q JOIN queue o ON o.id = q.overflow_queue LEFT JOIN "
        "queue o2 ON o2.id = o.overflow_queue LEFT JOIN queue o3 ON o3.id = o2.overflow_queue "
        "WHERE q.status != 'retired' ORDER BY chain_depth DESC, q.name"
    ),
    alert=("overflow_to_inactive", 0),
)

report(
    "queue_priority_pressure_by_client",
    "queues",
    "Queue status and priority pressure by client",
    (
        "SELECT cl.name AS client, COUNT(*) AS queues, SUM(q.status = 'active') AS "
        "active_queues, SUM(q.status = 'paused') AS paused_queues, SUM(q.status = 'planned') AS "
        "planned_queues, SUM(q.status = 'retired') AS retired_queues, SUM(q.status = 'active' "
        "AND q.priority <= 2) AS high_priority_active, COALESCE(SUM(CASE WHEN q.status = "
        "'active' THEN q.priority END), 0) * 10 / MAX(SUM(q.status = 'active'), 1) AS "
        "avg_priority_active_x10, COALESCE(SUM(CASE WHEN q.status = 'active' THEN "
        "q.target_answer_seconds END), 0) * 10 / MAX(SUM(q.status = 'active'), 1) AS "
        "avg_target_active_x10, COUNT(DISTINCT CASE WHEN q.status = 'active' THEN q.channel END) "
        "AS active_channels FROM queue q JOIN client cl ON cl.id = q.client GROUP BY cl.id, "
        "cl.name ORDER BY active_queues DESC, cl.name"
    ),
    alert=("paused_queues", 0),
)

report(
    "skill_certification_expiry_risk",
    "queues",
    "Active skill holders against certification expiry",
    (
        "SELECT s.name AS skill, s.category AS category, s.certification_required AS "
        "certification_required, COUNT(a.id) AS holders, COALESCE(SUM(a.expires_on IS NOT NULL "
        "AND (unixepoch(a.expires_on) - unixepoch(:as_of)) / 86400 BETWEEN 0 AND 30), 0) AS "
        "expiring_30, COALESCE(SUM(a.expires_on IS NOT NULL AND a.expires_on < :as_of), 0) AS "
        "past_expiry, COALESCE(SUM(a.id IS NOT NULL AND a.expires_on IS NULL), 0) AS no_expiry, "
        "COALESCE(MIN((unixepoch(a.expires_on) - unixepoch(:as_of)) / 86400), 9999) AS "
        "earliest_expiry_days, COALESCE(SUM(a.level), 0) * 10 / MAX(COUNT(a.id), 1) AS "
        "avg_level_x10 FROM skill s LEFT JOIN agent_skill a ON a.skill = s.id AND a.status = "
        "'active' WHERE s.status = 'active' GROUP BY s.id, s.name, s.category, "
        "s.certification_required ORDER BY past_expiry DESC, expiring_30 DESC, "
        "earliest_expiry_days, s.name"
    ),
    alert=("past_expiry", 0),
)

report(
    "agent_skill_depth_by_agent",
    "queues",
    "Skill depth and expiry exposure per active agent",
    (
        "SELECT ag.name AS agent, COUNT(a.id) AS skills, COALESCE(SUM(s.certification_required "
        "= 1), 0) AS cert_skills, COALESCE(SUM(a.level), 0) * 10 / MAX(COUNT(a.id), 1) AS "
        "avg_level_x10, COALESCE(MAX(a.level), 0) AS max_level, COALESCE(SUM(a.expires_on IS "
        "NOT NULL AND (unixepoch(a.expires_on) - unixepoch(:as_of)) / 86400 BETWEEN 0 AND 30), "
        "0) AS expiring_30, COALESCE(SUM(a.expires_on IS NOT NULL AND a.expires_on < :as_of), 0) "
        "AS past_expiry, COALESCE(SUM(a.id IS NOT NULL AND a.expires_on IS NULL), 0) AS "
        "no_expiry, (SELECT COUNT(DISTINCT qs.queue) FROM queue_skill qs JOIN agent_skill x ON "
        "x.skill = qs.skill AND x.agent = ag.id AND x.status = 'active' AND x.level >= "
        "qs.minimum_level WHERE qs.status = 'active') AS queues_partially_qualified FROM agent "
        "ag LEFT JOIN agent_skill a ON a.agent = ag.id AND a.status = 'active' LEFT JOIN skill "
        "s ON s.id = a.skill WHERE ag.status = 'active' GROUP BY ag.id, ag.name ORDER BY "
        "past_expiry DESC, expiring_30 DESC, ag.name"
    ),
    alert=("past_expiry", 0),
)
