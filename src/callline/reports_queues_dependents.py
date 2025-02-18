"""queues dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "queue_dependents_audit",
    "queues",
    "queue dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(DISTINCT t.id) AS records, COUNT(DISTINCT c0.id) AS "
        "queue_skill_records, COALESCE(SUM(c0.status NOT IN ('retired')),0) AS "
        "queue_skill_open, COALESCE(SUM(c0.minimum_level),0) AS "
        "queue_skill_minimum_level_total, COUNT(DISTINCT c1.id) AS sla_policy_records, "
        "COALESCE(SUM(c1.status NOT IN ('superseded')),0) AS sla_policy_open, "
        "COALESCE(SUM(c1.answer_within_seconds),0) AS sla_policy_answer_within_seconds_total, "
        "COUNT(DISTINCT c2.id) AS team_records, COALESCE(SUM(c2.status NOT IN ('disbanded')),0) "
        "AS team_open, COALESCE(SUM(c2.max_size),0) AS team_max_size_total, COUNT(DISTINCT "
        "c3.id) AS roster_entry_records, COALESCE(SUM(c3.status NOT IN ('cancelled')),0) AS "
        "roster_entry_open, COUNT(DISTINCT c4.id) AS shift_records, COALESCE(SUM(c4.status NOT "
        "IN ('cancelled')),0) AS shift_open, COALESCE(SUM(c4.planned_break_minutes),0) AS "
        "shift_planned_break_minutes_total, COUNT(DISTINCT c5.id) AS call_records, "
        "COALESCE(SUM(c5.status NOT IN ('abandoned')),0) AS call_open, "
        "COALESCE(SUM(c5.wait_seconds),0) AS call_wait_seconds_total, COUNT(DISTINCT c6.id) AS "
        "interaction_records, COALESCE(SUM(c6.status NOT IN ('closed')),0) AS interaction_open, "
        "COALESCE(SUM(c6.first_response_seconds),0) AS "
        "interaction_first_response_seconds_total, COUNT(DISTINCT c7.id) AS callback_records, "
        "COALESCE(SUM(c7.status NOT IN ('cancelled')),0) AS callback_open, "
        "COALESCE(SUM(c7.attempts),0) AS callback_attempts_total, COUNT(DISTINCT c8.id) AS "
        "ticket_records, COALESCE(SUM(c8.status NOT IN ('closed')),0) AS ticket_open, "
        "COUNT(DISTINCT c9.id) AS script_records, COALESCE(SUM(c9.status NOT IN ('retired')),0) "
        "AS script_open, COALESCE(SUM(c9.version),0) AS script_version_total, COUNT(DISTINCT "
        "c10.id) AS extension_records, COALESCE(SUM(c10.status NOT IN ('disabled')),0) AS "
        "extension_open, COUNT(DISTINCT c11.id) AS ivr_flow_records, COALESCE(SUM(c11.status "
        "NOT IN ('retired')),0) AS ivr_flow_open, COALESCE(SUM(c11.version),0) AS "
        "ivr_flow_version_total, COUNT(DISTINCT c12.id) AS forecast_records, "
        "COALESCE(SUM(c12.status NOT IN ('superseded')),0) AS forecast_open, "
        "COALESCE(SUM(c12.expected_contacts),0) AS forecast_expected_contacts_total, "
        "COUNT(DISTINCT c13.id) AS staffing_plan_records, COALESCE(SUM(c13.status NOT IN "
        "('superseded')),0) AS staffing_plan_open, COALESCE(SUM(c13.required_agents),0) AS "
        "staffing_plan_required_agents_total, COUNT(DISTINCT c14.id) AS "
        "service_snapshot_records, COALESCE(SUM(c14.status NOT IN ('reviewed')),0) AS "
        "service_snapshot_open, COALESCE(SUM(c14.offered),0) AS service_snapshot_offered_total "
        "FROM queue t LEFT JOIN queue_skill c0 ON c0.queue = t.id LEFT JOIN sla_policy c1 ON "
        "c1.queue = t.id LEFT JOIN team c2 ON c2.queue = t.id LEFT JOIN roster_entry c3 ON "
        "c3.queue = t.id LEFT JOIN shift c4 ON c4.queue = t.id LEFT JOIN call c5 ON c5.queue = "
        "t.id LEFT JOIN interaction c6 ON c6.queue = t.id LEFT JOIN callback c7 ON c7.queue = "
        "t.id LEFT JOIN ticket c8 ON c8.queue = t.id LEFT JOIN script c9 ON c9.queue = t.id "
        "LEFT JOIN extension c10 ON c10.queue = t.id LEFT JOIN ivr_flow c11 ON c11.queue = t.id "
        "LEFT JOIN forecast c12 ON c12.queue = t.id LEFT JOIN staffing_plan c13 ON c13.queue = "
        "t.id LEFT JOIN service_snapshot c14 ON c14.queue = t.id GROUP BY t.status ORDER BY "
        "t.status "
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
        "SELECT t.status AS status, COUNT(DISTINCT t.id) AS records, COUNT(DISTINCT c0.id) AS "
        "queue_skill_records, COALESCE(SUM(c0.status NOT IN ('retired')),0) AS "
        "queue_skill_open, COALESCE(SUM(c0.minimum_level),0) AS "
        "queue_skill_minimum_level_total, COUNT(DISTINCT c1.id) AS agent_skill_records, "
        "COALESCE(SUM(c1.status NOT IN ('revoked')),0) AS agent_skill_open, "
        "COALESCE(SUM(c1.level),0) AS agent_skill_level_total, COUNT(DISTINCT c2.id) AS "
        "training_course_records, COALESCE(SUM(c2.status NOT IN ('archived')),0) AS "
        "training_course_open, COALESCE(SUM(c2.duration_hours),0) AS "
        "training_course_duration_hours_total FROM skill t LEFT JOIN queue_skill c0 ON c0.skill "
        "= t.id LEFT JOIN agent_skill c1 ON c1.skill = t.id LEFT JOIN training_course c2 ON "
        "c2.skill = t.id GROUP BY t.status ORDER BY t.status "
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
        "SELECT t.status AS status, COUNT(DISTINCT t.id) AS records, COUNT(DISTINCT c0.id) AS "
        "call_records, COALESCE(SUM(c0.status NOT IN ('abandoned')),0) AS call_open, "
        "COALESCE(SUM(c0.wait_seconds),0) AS call_wait_seconds_total FROM disposition t LEFT "
        "JOIN call c0 ON c0.disposition = t.id GROUP BY t.status ORDER BY t.status "
    ),
)
