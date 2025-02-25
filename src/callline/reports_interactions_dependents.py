"""interactions dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "call_dependents_audit",
    "interactions",
    "call dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(DISTINCT t.id) AS records, COUNT(DISTINCT c0.id) AS "
        "survey_response_records, COALESCE(SUM(c0.status NOT IN ('actioned')),0) AS "
        "survey_response_open, COALESCE(SUM(c0.score),0) AS survey_response_score_total, "
        "COUNT(DISTINCT c1.id) AS qa_evaluation_records, COALESCE(SUM(c1.status NOT IN "
        "('final')),0) AS qa_evaluation_open, COALESCE(SUM(c1.score),0) AS "
        "qa_evaluation_score_total, COUNT(DISTINCT c2.id) AS recording_records, "
        "COALESCE(SUM(c2.status NOT IN ('deleted')),0) AS recording_open, "
        "COALESCE(SUM(c2.duration_seconds),0) AS recording_duration_seconds_total FROM call t "
        "LEFT JOIN survey_response c0 ON c0.call = t.id LEFT JOIN qa_evaluation c1 ON c1.call = "
        "t.id LEFT JOIN recording c2 ON c2.call = t.id GROUP BY t.status ORDER BY t.status "
    ),
)

report(
    "call_parent_context_audit",
    "interactions",
    "call records in queue context",
    (
        "SELECT p.code AS queue_code, p.status AS queue_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM call),1) AS share_bp, "
        "COALESCE(SUM(t.wait_seconds),0) AS total_wait_seconds, COALESCE(MAX(t.wait_seconds),0) "
        "AS max_wait_seconds, COALESCE(SUM(t.talk_seconds),0) AS total_talk_seconds, "
        "COALESCE(MAX(t.talk_seconds),0) AS max_talk_seconds FROM call t LEFT JOIN queue p ON "
        "p.id = t.queue GROUP BY p.code, p.status, t.status ORDER BY records DESC, p.code, "
        "t.status "
    ),
)

report(
    "interaction_parent_context_audit",
    "interactions",
    "interaction records in queue context",
    (
        "SELECT p.code AS queue_code, p.status AS queue_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM interaction),1) AS share_bp, "
        "COALESCE(SUM(t.first_response_seconds),0) AS total_first_response_seconds, "
        "COALESCE(MAX(t.first_response_seconds),0) AS max_first_response_seconds FROM "
        "interaction t LEFT JOIN queue p ON p.id = t.queue GROUP BY p.code, p.status, t.status "
        "ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "callback_parent_context_audit",
    "interactions",
    "callback records in queue context",
    (
        "SELECT p.code AS queue_code, p.status AS queue_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM callback),1) AS share_bp, "
        "COALESCE(SUM(t.attempts),0) AS total_attempts, COALESCE(MAX(t.attempts),0) AS "
        "max_attempts FROM callback t LEFT JOIN queue p ON p.id = t.queue GROUP BY p.code, "
        "p.status, t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "ticket_dependents_audit",
    "interactions",
    "ticket dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(DISTINCT t.id) AS records, COUNT(DISTINCT c0.id) AS "
        "escalation_records, COALESCE(SUM(c0.status NOT IN ('resolved')),0) AS escalation_open, "
        "COALESCE(SUM(c0.level),0) AS escalation_level_total FROM ticket t LEFT JOIN escalation "
        "c0 ON c0.ticket = t.id GROUP BY t.status ORDER BY t.status "
    ),
)

report(
    "ticket_parent_context_audit",
    "interactions",
    "ticket records in queue context",
    (
        "SELECT p.code AS queue_code, p.status AS queue_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM ticket),1) AS share_bp FROM "
        "ticket t LEFT JOIN queue p ON p.id = t.queue GROUP BY p.code, p.status, t.status ORDER "
        "BY records DESC, p.code, t.status "
    ),
)

report(
    "escalation_parent_context_audit",
    "interactions",
    "escalation records in ticket context",
    (
        "SELECT p.code AS ticket_code, p.status AS ticket_status, t.status AS status, COUNT(*) "
        "AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM escalation),1) AS share_bp, "
        "COALESCE(SUM(t.level),0) AS total_level, COALESCE(MAX(t.level),0) AS max_level FROM "
        "escalation t LEFT JOIN ticket p ON p.id = t.ticket GROUP BY p.code, p.status, t.status "
        "ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "survey_response_parent_context_audit",
    "interactions",
    "survey response records in call context",
    (
        "SELECT p.code AS call_code, p.status AS call_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM survey_response),1) AS share_bp, "
        "COALESCE(SUM(t.score),0) AS total_score, COALESCE(MAX(t.score),0) AS max_score FROM "
        "survey_response t LEFT JOIN call p ON p.id = t.call GROUP BY p.code, p.status, "
        "t.status ORDER BY records DESC, p.code, t.status "
    ),
)
