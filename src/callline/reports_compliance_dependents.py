"""compliance dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "compliance_check_dependents_audit",
    "compliance",
    "compliance check dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM audit_finding "
        "WHERE compliance_check = t.id) AS audit_finding_records, (SELECT COUNT(*) FROM "
        "audit_finding WHERE compliance_check = t.id AND status NOT IN ('accepted_risk')) AS "
        "audit_finding_open FROM compliance_check t GROUP BY t.status ORDER BY t.status "
    ),
)

report(
    "audit_finding_parent_context_audit",
    "compliance",
    "audit finding records in compliance check context",
    (
        "SELECT p.code AS compliance_check_code, p.status AS compliance_check_status, t.status "
        "AS status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "audit_finding),1) AS share_bp FROM audit_finding t LEFT JOIN compliance_check p ON "
        "p.id = t.compliance_check GROUP BY p.code, p.status, t.status ORDER BY records DESC, "
        "p.code, t.status "
    ),
)

report(
    "complaint_parent_context_audit",
    "compliance",
    "complaint records in client context",
    (
        "SELECT p.code AS client_code, p.status AS client_status, t.status AS status, COUNT(*) "
        "AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM complaint),1) AS share_bp "
        "FROM complaint t LEFT JOIN client p ON p.id = t.client GROUP BY p.code, p.status, "
        "t.status ORDER BY records DESC, p.code, t.status "
    ),
)
