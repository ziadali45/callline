"""campaigns dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "campaign_dependents_audit",
    "campaigns",
    "campaign dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM campaign_list "
        "WHERE campaign = t.id) AS campaign_list_records, (SELECT COUNT(*) FROM campaign_list "
        "WHERE campaign = t.id AND status NOT IN ('archived')) AS campaign_list_open, (SELECT "
        "COALESCE(SUM(record_count),0) FROM campaign_list WHERE campaign = t.id) AS "
        "campaign_list_record_count_total FROM campaign t GROUP BY t.status ORDER BY t.status "
    ),
)

report(
    "campaign_parent_context_audit",
    "campaigns",
    "campaign records in client context",
    (
        "SELECT p.code AS client_code, p.status AS client_status, t.status AS status, COUNT(*) "
        "AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM campaign),1) AS share_bp, "
        "COALESCE(SUM(t.budget),0) AS total_budget, COALESCE(MAX(t.budget),0) AS max_budget, "
        "COALESCE(SUM(t.target_conversions),0) AS total_target_conversions, "
        "COALESCE(MAX(t.target_conversions),0) AS max_target_conversions FROM campaign t LEFT "
        "JOIN client p ON p.id = t.client GROUP BY p.code, p.status, t.status ORDER BY records "
        "DESC, p.code, t.status "
    ),
)

report(
    "campaign_list_dependents_audit",
    "campaigns",
    "campaign list dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM lead WHERE list "
        "= t.id) AS lead_records, (SELECT COUNT(*) FROM lead WHERE list = t.id AND status NOT "
        "IN ('do_not_call')) AS lead_open, (SELECT COALESCE(SUM(priority),0) FROM lead WHERE "
        "list = t.id) AS lead_priority_total FROM campaign_list t GROUP BY t.status ORDER BY "
        "t.status "
    ),
)

report(
    "campaign_list_parent_context_audit",
    "campaigns",
    "campaign list records in campaign context",
    (
        "SELECT p.code AS campaign_code, p.status AS campaign_status, t.status AS status, "
        "COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM campaign_list),1) AS "
        "share_bp, COALESCE(SUM(t.record_count),0) AS total_record_count, "
        "COALESCE(MAX(t.record_count),0) AS max_record_count FROM campaign_list t LEFT JOIN "
        "campaign p ON p.id = t.campaign GROUP BY p.code, p.status, t.status ORDER BY records "
        "DESC, p.code, t.status "
    ),
)

report(
    "lead_dependents_audit",
    "campaigns",
    "lead dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM lead_attempt "
        "WHERE lead = t.id) AS lead_attempt_records, (SELECT COUNT(*) FROM lead_attempt WHERE "
        "lead = t.id AND status NOT IN ('verified')) AS lead_attempt_open FROM lead t GROUP BY "
        "t.status ORDER BY t.status "
    ),
)

report(
    "lead_parent_context_audit",
    "campaigns",
    "lead records in campaign list context",
    (
        "SELECT p.code AS list_code, p.status AS list_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM lead),1) AS share_bp, "
        "COALESCE(SUM(t.priority),0) AS total_priority, COALESCE(MAX(t.priority),0) AS "
        "max_priority, COALESCE(SUM(t.attempts),0) AS total_attempts, "
        "COALESCE(MAX(t.attempts),0) AS max_attempts FROM lead t LEFT JOIN campaign_list p ON "
        "p.id = t.list GROUP BY p.code, p.status, t.status ORDER BY records DESC, p.code, "
        "t.status "
    ),
)

report(
    "lead_attempt_parent_context_audit",
    "campaigns",
    "lead attempt records in lead context",
    (
        "SELECT p.code AS lead_code, p.status AS lead_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM lead_attempt),1) AS share_bp "
        "FROM lead_attempt t LEFT JOIN lead p ON p.id = t.lead GROUP BY p.code, p.status, "
        "t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "script_parent_context_audit",
    "campaigns",
    "script records in queue context",
    (
        "SELECT p.code AS queue_code, p.status AS queue_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM script),1) AS share_bp, "
        "COALESCE(SUM(t.version),0) AS total_version, COALESCE(MAX(t.version),0) AS max_version "
        "FROM script t LEFT JOIN queue p ON p.id = t.queue GROUP BY p.code, p.status, t.status "
        "ORDER BY records DESC, p.code, t.status "
    ),
)
