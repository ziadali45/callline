"""compliance audit reports: status ledgers, dimensions, numeric profiles, horizons."""

from callline.reports_engine import report

report(
    "compliance_check_status_ledger_audit",
    "compliance",
    "compliance check records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "compliance_check),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM compliance_check GROUP BY status "
        "ORDER BY records DESC, status "
    ),
)

report(
    "compliance_check_by_name_audit",
    "compliance",
    "compliance check records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM compliance_check),1) AS share_bp FROM compliance_check GROUP BY name, "
        "status ORDER BY records DESC, name, status "
    ),
)

report(
    "compliance_check_due_on_horizon_audit",
    "compliance",
    "compliance check due on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(due_on) < date(:as_of)) AS before_as_of, "
        "SUM(date(due_on) = date(:as_of)) AS on_as_of, SUM(date(due_on) > date(:as_of) AND "
        "date(due_on) <= date(:as_of, '+7 days')) AS within_week, SUM(date(due_on) > "
        "date(:as_of, '+7 days')) AS later, MIN(date(due_on)) AS earliest, MAX(date(due_on)) AS "
        "latest FROM compliance_check GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "audit_finding_status_ledger_audit",
    "compliance",
    "audit finding records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "audit_finding),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM audit_finding GROUP BY status ORDER "
        "BY records DESC, status "
    ),
)

report(
    "audit_finding_by_title_audit",
    "compliance",
    "audit finding records by title and status",
    (
        "SELECT title AS title, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM audit_finding),1) AS share_bp FROM audit_finding GROUP BY title, status "
        "ORDER BY records DESC, title, status "
    ),
)

report(
    "audit_finding_found_on_horizon_audit",
    "compliance",
    "audit finding found on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(found_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(found_on) = date(:as_of)) AS on_as_of, SUM(date(found_on) > "
        "date(:as_of) AND date(found_on) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(found_on) > date(:as_of, '+7 days')) AS later, MIN(date(found_on)) AS "
        "earliest, MAX(date(found_on)) AS latest FROM audit_finding GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "audit_finding_reference_audit",
    "compliance",
    "audit finding reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS compliance_check_code, "
        "r0.status AS compliance_check_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "audit_finding),1) AS share_bp FROM audit_finding t LEFT JOIN compliance_check r0 ON "
        "r0.id = t.compliance_check GROUP BY t.status, r0.code, r0.status ORDER BY records "
        "DESC, t.status "
    ),
)

report(
    "data_request_status_ledger_audit",
    "compliance",
    "data request records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "data_request),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM data_request GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "data_request_by_requester_ref_audit",
    "compliance",
    "data request records by requester ref and status",
    (
        "SELECT requester_ref AS requester_ref, status, COUNT(*) AS records, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM data_request),1) AS share_bp FROM data_request GROUP BY "
        "requester_ref, status ORDER BY records DESC, requester_ref, status "
    ),
)

report(
    "data_request_received_on_horizon_audit",
    "compliance",
    "data request received on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(received_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(received_on) = date(:as_of)) AS on_as_of, SUM(date(received_on) "
        "> date(:as_of) AND date(received_on) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(received_on) > date(:as_of, '+7 days')) AS later, MIN(date(received_on)) AS "
        "earliest, MAX(date(received_on)) AS latest FROM data_request GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "breach_incident_status_ledger_audit",
    "compliance",
    "breach incident records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "breach_incident),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(records_affected),0) AS "
        "total_records_affected, COALESCE(MAX(records_affected),0) AS max_records_affected FROM "
        "breach_incident GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "breach_incident_by_title_audit",
    "compliance",
    "breach incident records by title and status",
    (
        "SELECT title AS title, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM breach_incident),1) AS share_bp, COALESCE(SUM(records_affected),0) AS "
        "total_records_affected, COALESCE(MAX(records_affected),0) AS max_records_affected FROM "
        "breach_incident GROUP BY title, status ORDER BY records DESC, title, status "
    ),
)

report(
    "breach_incident_numeric_profile_audit",
    "compliance",
    "breach incident numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(records_affected),0) AS "
        "total_records_affected, COALESCE(SUM(records_affected),0) * 10 / COUNT(*) AS "
        "avg_records_affected_x10, MIN(records_affected) AS min_records_affected, "
        "MAX(records_affected) AS max_records_affected FROM breach_incident GROUP BY status "
        "ORDER BY status "
    ),
)

report(
    "breach_incident_discovered_at_horizon_audit",
    "compliance",
    "breach incident discovered at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(discovered_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(discovered_at) = date(:as_of)) AS on_as_of, "
        "SUM(date(discovered_at) > date(:as_of) AND date(discovered_at) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(discovered_at) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(discovered_at)) AS earliest, MAX(date(discovered_at)) AS latest FROM "
        "breach_incident GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "consent_record_status_ledger_audit",
    "compliance",
    "consent record records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "consent_record),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM consent_record GROUP BY status ORDER "
        "BY records DESC, status "
    ),
)

report(
    "consent_record_by_customer_ref_audit",
    "compliance",
    "consent record records by customer ref and status",
    (
        "SELECT customer_ref AS customer_ref, status, COUNT(*) AS records, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM consent_record),1) AS share_bp FROM consent_record GROUP BY "
        "customer_ref, status ORDER BY records DESC, customer_ref, status "
    ),
)

report(
    "consent_record_captured_at_horizon_audit",
    "compliance",
    "consent record captured at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(captured_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(captured_at) = date(:as_of)) AS on_as_of, SUM(date(captured_at) "
        "> date(:as_of) AND date(captured_at) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(captured_at) > date(:as_of, '+7 days')) AS later, MIN(date(captured_at)) AS "
        "earliest, MAX(date(captured_at)) AS latest FROM consent_record GROUP BY status ORDER "
        "BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "complaint_status_ledger_audit",
    "compliance",
    "complaint records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "complaint),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM complaint GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "complaint_by_customer_ref_audit",
    "compliance",
    "complaint records by customer ref and status",
    (
        "SELECT customer_ref AS customer_ref, status, COUNT(*) AS records, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM complaint),1) AS share_bp FROM complaint GROUP BY "
        "customer_ref, status ORDER BY records DESC, customer_ref, status "
    ),
)

report(
    "complaint_received_at_horizon_audit",
    "compliance",
    "complaint received at horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(received_at) < date(:as_of)) AS "
        "before_as_of, SUM(date(received_at) = date(:as_of)) AS on_as_of, SUM(date(received_at) "
        "> date(:as_of) AND date(received_at) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(received_at) > date(:as_of, '+7 days')) AS later, MIN(date(received_at)) AS "
        "earliest, MAX(date(received_at)) AS latest FROM complaint GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "complaint_reference_audit",
    "compliance",
    "complaint reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS client_code, r0.status AS "
        "client_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM complaint),1) AS share_bp "
        "FROM complaint t LEFT JOIN client r0 ON r0.id = t.client GROUP BY t.status, r0.code, "
        "r0.status ORDER BY records DESC, t.status "
    ),
)
