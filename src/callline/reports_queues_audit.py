"""queues audit reports: status ledgers, dimensions, numeric profiles, horizons."""

from callline.reports_engine import report

report(
    "queue_status_ledger_audit",
    "queues",
    "queue records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "queue),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(priority),0) AS "
        "total_priority, COALESCE(MAX(priority),0) AS max_priority, "
        "COALESCE(SUM(target_answer_seconds),0) AS total_target_answer_seconds, "
        "COALESCE(MAX(target_answer_seconds),0) AS max_target_answer_seconds FROM queue GROUP "
        "BY status ORDER BY records DESC, status "
    ),
)

report(
    "queue_by_name_audit",
    "queues",
    "queue records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM queue),1) AS share_bp, COALESCE(SUM(priority),0) AS total_priority, "
        "COALESCE(MAX(priority),0) AS max_priority, COALESCE(SUM(target_answer_seconds),0) AS "
        "total_target_answer_seconds, COALESCE(MAX(target_answer_seconds),0) AS "
        "max_target_answer_seconds FROM queue GROUP BY name, status ORDER BY records DESC, "
        "name, status "
    ),
)

report(
    "queue_numeric_profile_audit",
    "queues",
    "queue numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(priority),0) AS total_priority, "
        "COALESCE(SUM(priority),0) * 10 / COUNT(*) AS avg_priority_x10, MIN(priority) AS "
        "min_priority, MAX(priority) AS max_priority, COALESCE(SUM(target_answer_seconds),0) AS "
        "total_target_answer_seconds, COALESCE(SUM(target_answer_seconds),0) * 10 / COUNT(*) AS "
        "avg_target_answer_seconds_x10, MIN(target_answer_seconds) AS "
        "min_target_answer_seconds, MAX(target_answer_seconds) AS max_target_answer_seconds "
        "FROM queue GROUP BY status ORDER BY status "
    ),
)

report(
    "queue_reference_audit",
    "queues",
    "queue reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS client_code, r0.status AS "
        "client_status, r1.code AS overflow_queue_code, r1.status AS overflow_queue_status, "
        "COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM queue),1) AS share_bp FROM queue t LEFT "
        "JOIN client r0 ON r0.id = t.client LEFT JOIN queue r1 ON r1.id = t.overflow_queue "
        "GROUP BY t.status, r0.code, r0.status, r1.code, r1.status ORDER BY records DESC, "
        "t.status "
    ),
)

report(
    "skill_status_ledger_audit",
    "queues",
    "skill records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "skill),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM skill GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "skill_by_name_audit",
    "queues",
    "skill records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM skill),1) AS share_bp FROM skill GROUP BY name, status ORDER BY records "
        "DESC, name, status "
    ),
)

report(
    "queue_skill_status_ledger_audit",
    "queues",
    "queue skill records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "queue_skill),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(minimum_level),0) AS "
        "total_minimum_level, COALESCE(MAX(minimum_level),0) AS max_minimum_level, "
        "COALESCE(SUM(weight),0) AS total_weight, COALESCE(MAX(weight),0) AS max_weight FROM "
        "queue_skill GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "queue_skill_numeric_profile_audit",
    "queues",
    "queue skill numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(minimum_level),0) AS "
        "total_minimum_level, COALESCE(SUM(minimum_level),0) * 10 / COUNT(*) AS "
        "avg_minimum_level_x10, MIN(minimum_level) AS min_minimum_level, MAX(minimum_level) AS "
        "max_minimum_level, COALESCE(SUM(weight),0) AS total_weight, COALESCE(SUM(weight),0) * "
        "10 / COUNT(*) AS avg_weight_x10, MIN(weight) AS min_weight, MAX(weight) AS max_weight "
        "FROM queue_skill GROUP BY status ORDER BY status "
    ),
)

report(
    "queue_skill_reference_audit",
    "queues",
    "queue skill reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS queue_code, r0.status AS "
        "queue_status, r1.code AS skill_code, r1.status AS skill_status, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM queue_skill),1) AS share_bp FROM queue_skill t LEFT JOIN "
        "queue r0 ON r0.id = t.queue LEFT JOIN skill r1 ON r1.id = t.skill GROUP BY t.status, "
        "r0.code, r0.status, r1.code, r1.status ORDER BY records DESC, t.status "
    ),
)

report(
    "sla_policy_status_ledger_audit",
    "queues",
    "sla policy records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "sla_policy),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(answer_within_seconds),0) AS "
        "total_answer_within_seconds, COALESCE(MAX(answer_within_seconds),0) AS "
        "max_answer_within_seconds, COALESCE(SUM(answer_pct),0) AS total_answer_pct, "
        "COALESCE(MAX(answer_pct),0) AS max_answer_pct, COALESCE(SUM(resolution_hours),0) AS "
        "total_resolution_hours, COALESCE(MAX(resolution_hours),0) AS max_resolution_hours FROM "
        "sla_policy GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "sla_policy_by_name_audit",
    "queues",
    "sla policy records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM sla_policy),1) AS share_bp, COALESCE(SUM(answer_within_seconds),0) AS "
        "total_answer_within_seconds, COALESCE(MAX(answer_within_seconds),0) AS "
        "max_answer_within_seconds, COALESCE(SUM(answer_pct),0) AS total_answer_pct, "
        "COALESCE(MAX(answer_pct),0) AS max_answer_pct, COALESCE(SUM(resolution_hours),0) AS "
        "total_resolution_hours, COALESCE(MAX(resolution_hours),0) AS max_resolution_hours FROM "
        "sla_policy GROUP BY name, status ORDER BY records DESC, name, status "
    ),
)

report(
    "sla_policy_numeric_profile_audit",
    "queues",
    "sla policy numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(answer_within_seconds),0) AS "
        "total_answer_within_seconds, COALESCE(SUM(answer_within_seconds),0) * 10 / COUNT(*) AS "
        "avg_answer_within_seconds_x10, MIN(answer_within_seconds) AS "
        "min_answer_within_seconds, MAX(answer_within_seconds) AS max_answer_within_seconds, "
        "COALESCE(SUM(answer_pct),0) AS total_answer_pct, COALESCE(SUM(answer_pct),0) * 10 / "
        "COUNT(*) AS avg_answer_pct_x10, MIN(answer_pct) AS min_answer_pct, MAX(answer_pct) AS "
        "max_answer_pct, COALESCE(SUM(resolution_hours),0) AS total_resolution_hours, "
        "COALESCE(SUM(resolution_hours),0) * 10 / COUNT(*) AS avg_resolution_hours_x10, "
        "MIN(resolution_hours) AS min_resolution_hours, MAX(resolution_hours) AS "
        "max_resolution_hours FROM sla_policy GROUP BY status ORDER BY status "
    ),
)

report(
    "sla_policy_reference_audit",
    "queues",
    "sla policy reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS queue_code, r0.status AS "
        "queue_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM sla_policy),1) AS share_bp "
        "FROM sla_policy t LEFT JOIN queue r0 ON r0.id = t.queue GROUP BY t.status, r0.code, "
        "r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "disposition_status_ledger_audit",
    "queues",
    "disposition records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "disposition),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM disposition GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "disposition_by_name_audit",
    "queues",
    "disposition records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM disposition),1) AS share_bp FROM disposition GROUP BY name, status ORDER "
        "BY records DESC, name, status "
    ),
)

report(
    "wrapup_code_status_ledger_audit",
    "queues",
    "wrapup code records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "wrapup_code),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(max_seconds),0) AS "
        "total_max_seconds, COALESCE(MAX(max_seconds),0) AS max_max_seconds FROM wrapup_code "
        "GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "wrapup_code_by_name_audit",
    "queues",
    "wrapup code records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM wrapup_code),1) AS share_bp, COALESCE(SUM(max_seconds),0) AS "
        "total_max_seconds, COALESCE(MAX(max_seconds),0) AS max_max_seconds FROM wrapup_code "
        "GROUP BY name, status ORDER BY records DESC, name, status "
    ),
)

report(
    "wrapup_code_numeric_profile_audit",
    "queues",
    "wrapup code numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(max_seconds),0) AS total_max_seconds, "
        "COALESCE(SUM(max_seconds),0) * 10 / COUNT(*) AS avg_max_seconds_x10, MIN(max_seconds) "
        "AS min_max_seconds, MAX(max_seconds) AS max_max_seconds FROM wrapup_code GROUP BY "
        "status ORDER BY status "
    ),
)
