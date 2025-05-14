"""queues dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "queue_dependents_audit",
    "queues",
    "queue dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM queue_skill "
        "WHERE queue = t.id) AS queue_skill_records, (SELECT COUNT(*) FROM queue_skill WHERE "
        "queue = t.id AND status NOT IN ('retired')) AS queue_skill_open, (SELECT "
        "COALESCE(SUM(minimum_level),0) FROM queue_skill WHERE queue = t.id) AS "
        "queue_skill_minimum_level_total, (SELECT COUNT(*) FROM sla_policy WHERE queue = t.id) "
        "AS sla_policy_records, (SELECT COUNT(*) FROM sla_policy WHERE queue = t.id AND status "
        "NOT IN ('superseded')) AS sla_policy_open, (SELECT "
        "COALESCE(SUM(answer_within_seconds),0) FROM sla_policy WHERE queue = t.id) AS "
        "sla_policy_answer_within_seconds_total, (SELECT COUNT(*) FROM team WHERE queue = t.id) "
        "AS team_records, (SELECT COUNT(*) FROM team WHERE queue = t.id AND status NOT IN "
        "('disbanded')) AS team_open, (SELECT COALESCE(SUM(max_size),0) FROM team WHERE queue = "
        "t.id) AS team_max_size_total, (SELECT COUNT(*) FROM roster_entry WHERE queue = t.id) "
        "AS roster_entry_records, (SELECT COUNT(*) FROM roster_entry WHERE queue = t.id AND "
        "status NOT IN ('cancelled')) AS roster_entry_open, (SELECT COUNT(*) FROM shift WHERE "
        "queue = t.id) AS shift_records, (SELECT COUNT(*) FROM shift WHERE queue = t.id AND "
        "status NOT IN ('cancelled')) AS shift_open, (SELECT "
        "COALESCE(SUM(planned_break_minutes),0) FROM shift WHERE queue = t.id) AS "
        "shift_planned_break_minutes_total, (SELECT COUNT(*) FROM call WHERE queue = t.id) AS "
        "call_records, (SELECT COUNT(*) FROM call WHERE queue = t.id AND status NOT IN "
        "('abandoned')) AS call_open, (SELECT COALESCE(SUM(wait_seconds),0) FROM call WHERE "
        "queue = t.id) AS call_wait_seconds_total, (SELECT COUNT(*) FROM interaction WHERE "
        "queue = t.id) AS interaction_records, (SELECT COUNT(*) FROM interaction WHERE queue = "
        "t.id AND status NOT IN ('closed')) AS interaction_open, (SELECT "
        "COALESCE(SUM(first_response_seconds),0) FROM interaction WHERE queue = t.id) AS "
        "interaction_first_response_seconds_total, (SELECT COUNT(*) FROM callback WHERE queue = "
        "t.id) AS callback_records, (SELECT COUNT(*) FROM callback WHERE queue = t.id AND "
        "status NOT IN ('cancelled')) AS callback_open, (SELECT COALESCE(SUM(attempts),0) FROM "
        "callback WHERE queue = t.id) AS callback_attempts_total, (SELECT COUNT(*) FROM ticket "
        "WHERE queue = t.id) AS ticket_records, (SELECT COUNT(*) FROM ticket WHERE queue = t.id "
        "AND status NOT IN ('closed')) AS ticket_open, (SELECT COUNT(*) FROM script WHERE queue "
        "= t.id) AS script_records, (SELECT COUNT(*) FROM script WHERE queue = t.id AND status "
        "NOT IN ('retired')) AS script_open, (SELECT COALESCE(SUM(version),0) FROM script WHERE "
        "queue = t.id) AS script_version_total, (SELECT COUNT(*) FROM extension WHERE queue = "
        "t.id) AS extension_records, (SELECT COUNT(*) FROM extension WHERE queue = t.id AND "
        "status NOT IN ('disabled')) AS extension_open, (SELECT COUNT(*) FROM ivr_flow WHERE "
        "queue = t.id) AS ivr_flow_records, (SELECT COUNT(*) FROM ivr_flow WHERE queue = t.id "
        "AND status NOT IN ('retired')) AS ivr_flow_open, (SELECT COALESCE(SUM(version),0) FROM "
        "ivr_flow WHERE queue = t.id) AS ivr_flow_version_total, (SELECT COUNT(*) FROM forecast "
        "WHERE queue = t.id) AS forecast_records, (SELECT COUNT(*) FROM forecast WHERE queue = "
        "t.id AND status NOT IN ('superseded')) AS forecast_open, (SELECT "
        "COALESCE(SUM(expected_contacts),0) FROM forecast WHERE queue = t.id) AS "
        "forecast_expected_contacts_total, (SELECT COUNT(*) FROM staffing_plan WHERE queue = "
        "t.id) AS staffing_plan_records, (SELECT COUNT(*) FROM staffing_plan WHERE queue = t.id "
        "AND status NOT IN ('superseded')) AS staffing_plan_open, (SELECT "
        "COALESCE(SUM(required_agents),0) FROM staffing_plan WHERE queue = t.id) AS "
        "staffing_plan_required_agents_total, (SELECT COUNT(*) FROM service_snapshot WHERE "
        "queue = t.id) AS service_snapshot_records, (SELECT COUNT(*) FROM service_snapshot "
        "WHERE queue = t.id AND status NOT IN ('reviewed')) AS service_snapshot_open, (SELECT "
        "COALESCE(SUM(offered),0) FROM service_snapshot WHERE queue = t.id) AS "
        "service_snapshot_offered_total FROM queue t GROUP BY t.status ORDER BY t.status "
    ),
)

report(
    "queue_parent_context_audit",
    "queues",
    "queue records in client context",
    (
        "SELECT p.code AS client_code, p.status AS client_status, t.status AS status, COUNT(*) "
        "AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM queue),1) AS share_bp, "
        "COALESCE(SUM(t.priority),0) AS total_priority, COALESCE(MAX(t.priority),0) AS "
        "max_priority, COALESCE(SUM(t.target_answer_seconds),0) AS total_target_answer_seconds, "
        "COALESCE(MAX(t.target_answer_seconds),0) AS max_target_answer_seconds FROM queue t "
        "LEFT JOIN client p ON p.id = t.client GROUP BY p.code, p.status, t.status ORDER BY "
        "records DESC, p.code, t.status "
    ),
)

report(
    "skill_dependents_audit",
    "queues",
    "skill dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM queue_skill "
        "WHERE skill = t.id) AS queue_skill_records, (SELECT COUNT(*) FROM queue_skill WHERE "
        "skill = t.id AND status NOT IN ('retired')) AS queue_skill_open, (SELECT "
        "COALESCE(SUM(minimum_level),0) FROM queue_skill WHERE skill = t.id) AS "
        "queue_skill_minimum_level_total, (SELECT COUNT(*) FROM agent_skill WHERE skill = t.id) "
        "AS agent_skill_records, (SELECT COUNT(*) FROM agent_skill WHERE skill = t.id AND "
        "status NOT IN ('revoked')) AS agent_skill_open, (SELECT COALESCE(SUM(level),0) FROM "
        "agent_skill WHERE skill = t.id) AS agent_skill_level_total, (SELECT COUNT(*) FROM "
        "training_course WHERE skill = t.id) AS training_course_records, (SELECT COUNT(*) FROM "
        "training_course WHERE skill = t.id AND status NOT IN ('archived')) AS "
        "training_course_open, (SELECT COALESCE(SUM(duration_hours),0) FROM training_course "
        "WHERE skill = t.id) AS training_course_duration_hours_total FROM skill t GROUP BY "
        "t.status ORDER BY t.status "
    ),
)

report(
    "queue_skill_parent_context_audit",
    "queues",
    "queue skill records in queue context",
    (
        "SELECT p.code AS queue_code, p.status AS queue_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM queue_skill),1) AS share_bp, "
        "COALESCE(SUM(t.minimum_level),0) AS total_minimum_level, "
        "COALESCE(MAX(t.minimum_level),0) AS max_minimum_level, COALESCE(SUM(t.weight),0) AS "
        "total_weight, COALESCE(MAX(t.weight),0) AS max_weight FROM queue_skill t LEFT JOIN "
        "queue p ON p.id = t.queue GROUP BY p.code, p.status, t.status ORDER BY records DESC, "
        "p.code, t.status "
    ),
)

report(
    "sla_policy_parent_context_audit",
    "queues",
    "sla policy records in queue context",
    (
        "SELECT p.code AS queue_code, p.status AS queue_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM sla_policy),1) AS share_bp, "
        "COALESCE(SUM(t.answer_within_seconds),0) AS total_answer_within_seconds, "
        "COALESCE(MAX(t.answer_within_seconds),0) AS max_answer_within_seconds, "
        "COALESCE(SUM(t.answer_pct),0) AS total_answer_pct, COALESCE(MAX(t.answer_pct),0) AS "
        "max_answer_pct FROM sla_policy t LEFT JOIN queue p ON p.id = t.queue GROUP BY p.code, "
        "p.status, t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "disposition_dependents_audit",
    "queues",
    "disposition dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM call WHERE "
        "disposition = t.id) AS call_records, (SELECT COUNT(*) FROM call WHERE disposition = "
        "t.id AND status NOT IN ('abandoned')) AS call_open, (SELECT "
        "COALESCE(SUM(wait_seconds),0) FROM call WHERE disposition = t.id) AS "
        "call_wait_seconds_total FROM disposition t GROUP BY t.status ORDER BY t.status "
    ),
)
