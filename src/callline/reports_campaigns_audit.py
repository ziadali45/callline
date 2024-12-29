"""campaigns audit reports: status ledgers, dimensions, numeric profiles, horizons."""

from callline.reports_engine import report

report(
    "campaign_status_ledger_audit",
    "campaigns",
    "campaign records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "campaign),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(budget),0) AS total_budget, "
        "COALESCE(MAX(budget),0) AS max_budget, COALESCE(SUM(target_conversions),0) AS "
        "total_target_conversions, COALESCE(MAX(target_conversions),0) AS "
        "max_target_conversions FROM campaign GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "campaign_by_name_audit",
    "campaigns",
    "campaign records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM campaign),1) AS share_bp, COALESCE(SUM(budget),0) AS total_budget, "
        "COALESCE(MAX(budget),0) AS max_budget, COALESCE(SUM(target_conversions),0) AS "
        "total_target_conversions, COALESCE(MAX(target_conversions),0) AS "
        "max_target_conversions FROM campaign GROUP BY name, status ORDER BY records DESC, "
        "name, status "
    ),
)

report(
    "campaign_numeric_profile_audit",
    "campaigns",
    "campaign numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(budget),0) AS total_budget, "
        "COALESCE(SUM(budget),0) * 10 / COUNT(*) AS avg_budget_x10, MIN(budget) AS min_budget, "
        "MAX(budget) AS max_budget, COALESCE(SUM(target_conversions),0) AS "
        "total_target_conversions, COALESCE(SUM(target_conversions),0) * 10 / COUNT(*) AS "
        "avg_target_conversions_x10, MIN(target_conversions) AS min_target_conversions, "
        "MAX(target_conversions) AS max_target_conversions FROM campaign GROUP BY status ORDER "
        "BY status "
    ),
)

report(
    "campaign_starts_on_horizon_audit",
    "campaigns",
    "campaign starts on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(starts_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(starts_on) = date(:as_of)) AS on_as_of, SUM(date(starts_on) > "
        "date(:as_of) AND date(starts_on) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(starts_on) > date(:as_of, '+7 days')) AS later, MIN(date(starts_on)) AS "
        "earliest, MAX(date(starts_on)) AS latest FROM campaign GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "campaign_reference_audit",
    "campaigns",
    "campaign reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS client_code, r0.status AS "
        "client_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM campaign),1) AS share_bp "
        "FROM campaign t LEFT JOIN client r0 ON r0.id = t.client GROUP BY t.status, r0.code, "
        "r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "campaign_list_status_ledger_audit",
    "campaigns",
    "campaign list records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "campaign_list),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(record_count),0) AS "
        "total_record_count, COALESCE(MAX(record_count),0) AS max_record_count FROM "
        "campaign_list GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "campaign_list_by_name_audit",
    "campaigns",
    "campaign list records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM campaign_list),1) AS share_bp, COALESCE(SUM(record_count),0) AS "
        "total_record_count, COALESCE(MAX(record_count),0) AS max_record_count FROM "
        "campaign_list GROUP BY name, status ORDER BY records DESC, name, status "
    ),
)

report(
    "campaign_list_numeric_profile_audit",
    "campaigns",
    "campaign list numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(record_count),0) AS "
        "total_record_count, COALESCE(SUM(record_count),0) * 10 / COUNT(*) AS "
        "avg_record_count_x10, MIN(record_count) AS min_record_count, MAX(record_count) AS "
        "max_record_count FROM campaign_list GROUP BY status ORDER BY status "
    ),
)

report(
    "campaign_list_loaded_on_horizon_audit",
    "campaigns",
    "campaign list loaded on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(loaded_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(loaded_on) = date(:as_of)) AS on_as_of, SUM(date(loaded_on) > "
        "date(:as_of) AND date(loaded_on) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(loaded_on) > date(:as_of, '+7 days')) AS later, MIN(date(loaded_on)) AS "
        "earliest, MAX(date(loaded_on)) AS latest FROM campaign_list GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "campaign_list_reference_audit",
    "campaigns",
    "campaign list reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS campaign_code, r0.status AS "
        "campaign_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM campaign_list),1) AS "
        "share_bp FROM campaign_list t LEFT JOIN campaign r0 ON r0.id = t.campaign GROUP BY "
        "t.status, r0.code, r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "lead_status_ledger_audit",
    "campaigns",
    "lead records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "lead),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(priority),0) AS "
        "total_priority, COALESCE(MAX(priority),0) AS max_priority, COALESCE(SUM(attempts),0) "
        "AS total_attempts, COALESCE(MAX(attempts),0) AS max_attempts FROM lead GROUP BY status "
        "ORDER BY records DESC, status "
    ),
)

report(
    "lead_by_name_audit",
    "campaigns",
    "lead records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM lead),1) AS share_bp, COALESCE(SUM(priority),0) AS total_priority, "
        "COALESCE(MAX(priority),0) AS max_priority, COALESCE(SUM(attempts),0) AS "
        "total_attempts, COALESCE(MAX(attempts),0) AS max_attempts FROM lead GROUP BY name, "
        "status ORDER BY records DESC, name, status "
    ),
)

report(
    "lead_numeric_profile_audit",
    "campaigns",
    "lead numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(priority),0) AS total_priority, "
        "COALESCE(SUM(priority),0) * 10 / COUNT(*) AS avg_priority_x10, MIN(priority) AS "
        "min_priority, MAX(priority) AS max_priority, COALESCE(SUM(attempts),0) AS "
        "total_attempts, COALESCE(SUM(attempts),0) * 10 / COUNT(*) AS avg_attempts_x10, "
        "MIN(attempts) AS min_attempts, MAX(attempts) AS max_attempts FROM lead GROUP BY status "
        "ORDER BY status "
    ),
)

report(
    "lead_last_attempt_at_horizon_audit",
    "campaigns",
    "lead last attempt at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(last_attempt_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(last_attempt_at) = date(:as_of)) AS on_as_of, "
        "SUM(date(last_attempt_at) > date(:as_of) AND date(last_attempt_at) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(last_attempt_at) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(last_attempt_at)) AS earliest, MAX(date(last_attempt_at)) AS latest FROM lead "
        "GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "lead_reference_audit",
    "campaigns",
    "lead reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS list_code, r0.status AS "
        "list_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM lead),1) AS share_bp FROM "
        "lead t LEFT JOIN campaign_list r0 ON r0.id = t.list GROUP BY t.status, r0.code, "
        "r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "lead_attempt_status_ledger_audit",
    "campaigns",
    "lead attempt records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "lead_attempt),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM lead_attempt GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "lead_attempt_by_outcome_audit",
    "campaigns",
    "lead attempt records by outcome and status",
    (
        "SELECT outcome AS outcome, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM lead_attempt),1) AS share_bp FROM lead_attempt GROUP BY outcome, status "
        "ORDER BY records DESC, outcome, status "
    ),
)

report(
    "lead_attempt_attempted_at_horizon_audit",
    "campaigns",
    "lead attempt attempted at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(attempted_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(attempted_at) = date(:as_of)) AS on_as_of, "
        "SUM(date(attempted_at) > date(:as_of) AND date(attempted_at) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(attempted_at) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(attempted_at)) AS earliest, MAX(date(attempted_at)) AS latest FROM "
        "lead_attempt GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "lead_attempt_reference_audit",
    "campaigns",
    "lead attempt reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS lead_code, r0.status AS "
        "lead_status, r1.code AS agent_code, r1.status AS agent_status, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM lead_attempt),1) AS share_bp FROM lead_attempt t LEFT JOIN "
        "lead r0 ON r0.id = t.lead LEFT JOIN agent r1 ON r1.id = t.agent GROUP BY t.status, "
        "r0.code, r0.status, r1.code, r1.status ORDER BY records DESC, t.status "
    ),
)

report(
    "script_status_ledger_audit",
    "campaigns",
    "script records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "script),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(version),0) AS "
        "total_version, COALESCE(MAX(version),0) AS max_version FROM script GROUP BY status "
        "ORDER BY records DESC, status "
    ),
)

report(
    "script_by_name_audit",
    "campaigns",
    "script records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM script),1) AS share_bp, COALESCE(SUM(version),0) AS total_version, "
        "COALESCE(MAX(version),0) AS max_version FROM script GROUP BY name, status ORDER BY "
        "records DESC, name, status "
    ),
)

report(
    "script_numeric_profile_audit",
    "campaigns",
    "script numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(version),0) AS total_version, "
        "COALESCE(SUM(version),0) * 10 / COUNT(*) AS avg_version_x10, MIN(version) AS "
        "min_version, MAX(version) AS max_version FROM script GROUP BY status ORDER BY status "
    ),
)

report(
    "script_reference_audit",
    "campaigns",
    "script reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS queue_code, r0.status AS "
        "queue_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM script),1) AS share_bp FROM "
        "script t LEFT JOIN queue r0 ON r0.id = t.queue GROUP BY t.status, r0.code, r0.status "
        "ORDER BY records DESC, t.status "
    ),
)

report(
    "knowledge_article_status_ledger_audit",
    "campaigns",
    "knowledge article records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "knowledge_article),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) "
        "AS last_created, COUNT(DISTINCT code) AS codes FROM knowledge_article GROUP BY status "
        "ORDER BY records DESC, status "
    ),
)

report(
    "knowledge_article_by_title_audit",
    "campaigns",
    "knowledge article records by title and status",
    (
        "SELECT title AS title, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM knowledge_article),1) AS share_bp FROM knowledge_article GROUP BY title, "
        "status ORDER BY records DESC, title, status "
    ),
)

report(
    "knowledge_article_review_due_on_horizon_audit",
    "campaigns",
    "knowledge article review due on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(review_due_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(review_due_on) = date(:as_of)) AS on_as_of, "
        "SUM(date(review_due_on) > date(:as_of) AND date(review_due_on) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(review_due_on) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(review_due_on)) AS earliest, MAX(date(review_due_on)) AS latest FROM "
        "knowledge_article GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)
