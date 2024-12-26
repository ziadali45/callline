"""interactions audit reports: status ledgers, dimensions, numeric profiles, horizons."""

from callline.reports_engine import report

report(
    "call_status_ledger_audit",
    "interactions",
    "call records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "call),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(wait_seconds),0) AS "
        "total_wait_seconds, COALESCE(MAX(wait_seconds),0) AS max_wait_seconds, "
        "COALESCE(SUM(talk_seconds),0) AS total_talk_seconds, COALESCE(MAX(talk_seconds),0) AS "
        "max_talk_seconds, COALESCE(SUM(wrapup_seconds),0) AS total_wrapup_seconds, "
        "COALESCE(MAX(wrapup_seconds),0) AS max_wrapup_seconds FROM call GROUP BY status ORDER "
        "BY records DESC, status "
    ),
)

report(
    "call_by_caller_number_audit",
    "interactions",
    "call records by caller number and status",
    (
        "SELECT caller_number AS caller_number, status, COUNT(*) AS records, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM call),1) AS share_bp, COALESCE(SUM(wait_seconds),0) AS "
        "total_wait_seconds, COALESCE(MAX(wait_seconds),0) AS max_wait_seconds, "
        "COALESCE(SUM(talk_seconds),0) AS total_talk_seconds, COALESCE(MAX(talk_seconds),0) AS "
        "max_talk_seconds, COALESCE(SUM(wrapup_seconds),0) AS total_wrapup_seconds, "
        "COALESCE(MAX(wrapup_seconds),0) AS max_wrapup_seconds FROM call GROUP BY "
        "caller_number, status ORDER BY records DESC, caller_number, status "
    ),
)

report(
    "call_numeric_profile_audit",
    "interactions",
    "call numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(wait_seconds),0) AS "
        "total_wait_seconds, COALESCE(SUM(wait_seconds),0) * 10 / COUNT(*) AS "
        "avg_wait_seconds_x10, MIN(wait_seconds) AS min_wait_seconds, MAX(wait_seconds) AS "
        "max_wait_seconds, COALESCE(SUM(talk_seconds),0) AS total_talk_seconds, "
        "COALESCE(SUM(talk_seconds),0) * 10 / COUNT(*) AS avg_talk_seconds_x10, "
        "MIN(talk_seconds) AS min_talk_seconds, MAX(talk_seconds) AS max_talk_seconds, "
        "COALESCE(SUM(wrapup_seconds),0) AS total_wrapup_seconds, "
        "COALESCE(SUM(wrapup_seconds),0) * 10 / COUNT(*) AS avg_wrapup_seconds_x10, "
        "MIN(wrapup_seconds) AS min_wrapup_seconds, MAX(wrapup_seconds) AS max_wrapup_seconds "
        "FROM call GROUP BY status ORDER BY status "
    ),
)

report(
    "call_started_at_horizon_audit",
    "interactions",
    "call started at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(started_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(started_at) = date(:as_of)) AS on_as_of, SUM(date(started_at) > "
        "date(:as_of) AND date(started_at) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(started_at) > date(:as_of, '+7 days')) AS later, MIN(date(started_at)) AS "
        "earliest, MAX(date(started_at)) AS latest FROM call GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "call_reference_audit",
    "interactions",
    "call reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS queue_code, r0.status AS "
        "queue_status, r1.code AS agent_code, r1.status AS agent_status, r2.code AS "
        "disposition_code, r2.status AS disposition_status, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM call),1) AS share_bp FROM call t LEFT JOIN queue r0 ON r0.id = t.queue "
        "LEFT JOIN agent r1 ON r1.id = t.agent LEFT JOIN disposition r2 ON r2.id = "
        "t.disposition GROUP BY t.status, r0.code, r0.status, r1.code, r1.status, r2.code, "
        "r2.status ORDER BY records DESC, t.status "
    ),
)

report(
    "interaction_status_ledger_audit",
    "interactions",
    "interaction records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "interaction),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(first_response_seconds),0) "
        "AS total_first_response_seconds, COALESCE(MAX(first_response_seconds),0) AS "
        "max_first_response_seconds FROM interaction GROUP BY status ORDER BY records DESC, "
        "status "
    ),
)

report(
    "interaction_by_channel_audit",
    "interactions",
    "interaction records by channel and status",
    (
        "SELECT channel AS channel, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM interaction),1) AS share_bp, COALESCE(SUM(first_response_seconds),0) AS "
        "total_first_response_seconds, COALESCE(MAX(first_response_seconds),0) AS "
        "max_first_response_seconds FROM interaction GROUP BY channel, status ORDER BY records "
        "DESC, channel, status "
    ),
)

report(
    "interaction_numeric_profile_audit",
    "interactions",
    "interaction numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(first_response_seconds),0) AS "
        "total_first_response_seconds, COALESCE(SUM(first_response_seconds),0) * 10 / COUNT(*) "
        "AS avg_first_response_seconds_x10, MIN(first_response_seconds) AS "
        "min_first_response_seconds, MAX(first_response_seconds) AS max_first_response_seconds "
        "FROM interaction GROUP BY status ORDER BY status "
    ),
)

report(
    "interaction_started_at_horizon_audit",
    "interactions",
    "interaction started at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(started_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(started_at) = date(:as_of)) AS on_as_of, SUM(date(started_at) > "
        "date(:as_of) AND date(started_at) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(started_at) > date(:as_of, '+7 days')) AS later, MIN(date(started_at)) AS "
        "earliest, MAX(date(started_at)) AS latest FROM interaction GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "interaction_reference_audit",
    "interactions",
    "interaction reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS queue_code, r0.status AS "
        "queue_status, r1.code AS agent_code, r1.status AS agent_status, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM interaction),1) AS share_bp FROM interaction t LEFT JOIN "
        "queue r0 ON r0.id = t.queue LEFT JOIN agent r1 ON r1.id = t.agent GROUP BY t.status, "
        "r0.code, r0.status, r1.code, r1.status ORDER BY records DESC, t.status "
    ),
)

report(
    "callback_status_ledger_audit",
    "interactions",
    "callback records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "callback),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(attempts),0) AS "
        "total_attempts, COALESCE(MAX(attempts),0) AS max_attempts FROM callback GROUP BY "
        "status ORDER BY records DESC, status "
    ),
)

report(
    "callback_by_phone_number_audit",
    "interactions",
    "callback records by phone number and status",
    (
        "SELECT phone_number AS phone_number, status, COUNT(*) AS records, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM callback),1) AS share_bp, COALESCE(SUM(attempts),0) AS "
        "total_attempts, COALESCE(MAX(attempts),0) AS max_attempts FROM callback GROUP BY "
        "phone_number, status ORDER BY records DESC, phone_number, status "
    ),
)

report(
    "callback_numeric_profile_audit",
    "interactions",
    "callback numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(attempts),0) AS total_attempts, "
        "COALESCE(SUM(attempts),0) * 10 / COUNT(*) AS avg_attempts_x10, MIN(attempts) AS "
        "min_attempts, MAX(attempts) AS max_attempts FROM callback GROUP BY status ORDER BY "
        "status "
    ),
)

report(
    "callback_due_at_horizon_audit",
    "interactions",
    "callback due at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(due_at) < date(:as_of)) AS before_as_of, "
        "SUM(date(due_at) = date(:as_of)) AS on_as_of, SUM(date(due_at) > date(:as_of) AND "
        "date(due_at) <= date(:as_of, '+7 days')) AS within_week, SUM(date(due_at) > "
        "date(:as_of, '+7 days')) AS later, MIN(date(due_at)) AS earliest, MAX(date(due_at)) AS "
        "latest FROM callback GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "callback_reference_audit",
    "interactions",
    "callback reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS queue_code, r0.status AS "
        "queue_status, r1.code AS agent_code, r1.status AS agent_status, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM callback),1) AS share_bp FROM callback t LEFT JOIN queue r0 "
        "ON r0.id = t.queue LEFT JOIN agent r1 ON r1.id = t.agent GROUP BY t.status, r0.code, "
        "r0.status, r1.code, r1.status ORDER BY records DESC, t.status "
    ),
)

report(
    "ticket_status_ledger_audit",
    "interactions",
    "ticket records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "ticket),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM ticket GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "ticket_by_subject_audit",
    "interactions",
    "ticket records by subject and status",
    (
        "SELECT subject AS subject, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM ticket),1) AS share_bp FROM ticket GROUP BY subject, status ORDER BY "
        "records DESC, subject, status "
    ),
)

report(
    "ticket_opened_at_horizon_audit",
    "interactions",
    "ticket opened at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(opened_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(opened_at) = date(:as_of)) AS on_as_of, SUM(date(opened_at) > "
        "date(:as_of) AND date(opened_at) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(opened_at) > date(:as_of, '+7 days')) AS later, MIN(date(opened_at)) AS "
        "earliest, MAX(date(opened_at)) AS latest FROM ticket GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "ticket_reference_audit",
    "interactions",
    "ticket reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS queue_code, r0.status AS "
        "queue_status, r1.code AS agent_code, r1.status AS agent_status, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM ticket),1) AS share_bp FROM ticket t LEFT JOIN queue r0 ON "
        "r0.id = t.queue LEFT JOIN agent r1 ON r1.id = t.agent GROUP BY t.status, r0.code, "
        "r0.status, r1.code, r1.status ORDER BY records DESC, t.status "
    ),
)

report(
    "escalation_status_ledger_audit",
    "interactions",
    "escalation records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "escalation),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(level),0) AS total_level, "
        "COALESCE(MAX(level),0) AS max_level FROM escalation GROUP BY status ORDER BY records "
        "DESC, status "
    ),
)

report(
    "escalation_by_reason_audit",
    "interactions",
    "escalation records by reason and status",
    (
        "SELECT reason AS reason, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM escalation),1) AS share_bp, COALESCE(SUM(level),0) AS total_level, "
        "COALESCE(MAX(level),0) AS max_level FROM escalation GROUP BY reason, status ORDER BY "
        "records DESC, reason, status "
    ),
)

report(
    "escalation_numeric_profile_audit",
    "interactions",
    "escalation numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(level),0) AS total_level, "
        "COALESCE(SUM(level),0) * 10 / COUNT(*) AS avg_level_x10, MIN(level) AS min_level, "
        "MAX(level) AS max_level FROM escalation GROUP BY status ORDER BY status "
    ),
)

report(
    "escalation_raised_at_horizon_audit",
    "interactions",
    "escalation raised at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(raised_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(raised_at) = date(:as_of)) AS on_as_of, SUM(date(raised_at) > "
        "date(:as_of) AND date(raised_at) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(raised_at) > date(:as_of, '+7 days')) AS later, MIN(date(raised_at)) AS "
        "earliest, MAX(date(raised_at)) AS latest FROM escalation GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "escalation_reference_audit",
    "interactions",
    "escalation reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS ticket_code, r0.status AS "
        "ticket_status, r1.code AS raised_by_code, r1.status AS raised_by_status, COUNT(*) * "
        "10000 / MAX((SELECT COUNT(*) FROM escalation),1) AS share_bp FROM escalation t LEFT "
        "JOIN ticket r0 ON r0.id = t.ticket LEFT JOIN agent r1 ON r1.id = t.raised_by GROUP BY "
        "t.status, r0.code, r0.status, r1.code, r1.status ORDER BY records DESC, t.status "
    ),
)

report(
    "survey_response_status_ledger_audit",
    "interactions",
    "survey response records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "survey_response),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(score),0) AS total_score, "
        "COALESCE(MAX(score),0) AS max_score FROM survey_response GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "survey_response_by_comment_audit",
    "interactions",
    "survey response records by comment and status",
    (
        "SELECT comment AS comment, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM survey_response),1) AS share_bp, COALESCE(SUM(score),0) AS total_score, "
        "COALESCE(MAX(score),0) AS max_score FROM survey_response GROUP BY comment, status "
        "ORDER BY records DESC, comment, status "
    ),
)

report(
    "survey_response_numeric_profile_audit",
    "interactions",
    "survey response numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(score),0) AS total_score, "
        "COALESCE(SUM(score),0) * 10 / COUNT(*) AS avg_score_x10, MIN(score) AS min_score, "
        "MAX(score) AS max_score FROM survey_response GROUP BY status ORDER BY status "
    ),
)

report(
    "survey_response_received_at_horizon_audit",
    "interactions",
    "survey response received at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(received_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(received_at) = date(:as_of)) AS on_as_of, SUM(date(received_at) "
        "> date(:as_of) AND date(received_at) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(received_at) > date(:as_of, '+7 days')) AS later, MIN(date(received_at)) AS "
        "earliest, MAX(date(received_at)) AS latest FROM survey_response GROUP BY status ORDER "
        "BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "survey_response_reference_audit",
    "interactions",
    "survey response reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS call_code, r0.status AS "
        "call_status, r1.code AS agent_code, r1.status AS agent_status, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM survey_response),1) AS share_bp FROM survey_response t LEFT "
        "JOIN call r0 ON r0.id = t.call LEFT JOIN agent r1 ON r1.id = t.agent GROUP BY "
        "t.status, r0.code, r0.status, r1.code, r1.status ORDER BY records DESC, t.status "
    ),
)
