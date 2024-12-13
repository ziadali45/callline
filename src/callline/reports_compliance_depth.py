"""Report declarations: compliance depth views.

Second-order compliance views: check area load, finding severity
ageing, data-request kind load, breach severity exposure, consent
purpose mix, complaint category load, owner check depth, and
client complaint depth. Shares are basis points.
"""

from callline.reports_engine import report

report(
    "check_area_load",
    "compliance",
    "Compliance checks by area",
    (
        "SELECT area, COUNT(*) AS checks, SUM(status = 'passed') AS passed, "
        "SUM(status = 'failed') AS failed, SUM(status = 'in_progress') AS in_progress, "
        "COUNT(DISTINCT owner) AS owners, MIN(due_on) AS earliest_due "
        "FROM compliance_check GROUP BY area ORDER BY area"
    ),
    alert=("failed", 1),
)
report(
    "finding_severity_load",
    "compliance",
    "Audit findings by severity",
    (
        "SELECT severity, COUNT(*) AS findings, SUM(status = 'open') AS open_findings, "
        "SUM(status = 'resolved') AS resolved, SUM(status = 'accepted_risk') AS accepted_risk, "
        "COUNT(DISTINCT compliance_check) AS checks FROM audit_finding "
        "GROUP BY severity ORDER BY severity"
    ),
    alert=("open_findings", 2),
)
report(
    "data_request_kind_load",
    "compliance",
    "Data requests by kind",
    (
        "SELECT kind, COUNT(*) AS requests, SUM(status = 'fulfilled') AS fulfilled, "
        "SUM(status = 'in_progress') AS in_progress, SUM(status = 'rejected') AS rejected, "
        "MIN(due_on) AS earliest_due FROM data_request GROUP BY kind ORDER BY kind"
    ),
)
report(
    "breach_severity_exposure",
    "compliance",
    "Breaches by severity",
    (
        "SELECT severity, COUNT(*) AS incidents, SUM(records_affected) AS records_affected, "
        "MAX(records_affected) AS max_records, SUM(notified) AS notified, "
        "SUM(status = 'closed') AS closed FROM breach_incident "
        "GROUP BY severity ORDER BY severity"
    ),
    alert=("records_affected", 1000),
)
report(
    "consent_purpose_mix",
    "compliance",
    "Consent by purpose",
    (
        "SELECT purpose, COUNT(*) AS records, SUM(granted) AS granted, "
        "SUM(status = 'withdrawn') AS withdrawn, SUM(status = 'active') AS active, "
        "COUNT(DISTINCT source) AS sources FROM consent_record "
        "GROUP BY purpose ORDER BY purpose"
    ),
    alert=("withdrawn", 2),
)
report(
    "complaint_category_load",
    "compliance",
    "Complaints by category",
    (
        "SELECT category, COUNT(*) AS complaints, SUM(status = 'upheld') AS upheld, "
        "SUM(status = 'investigating') AS investigating, SUM(status = 'closed') AS closed, "
        "COUNT(DISTINCT client) AS clients FROM complaint "
        "GROUP BY category ORDER BY category"
    ),
    alert=("upheld", 2),
)
report(
    "check_owner_depth",
    "compliance",
    "Check depth by owner",
    (
        "SELECT owner, COUNT(*) AS checks, SUM(status = 'passed') AS passed, "
        "SUM(status = 'failed') AS failed, COUNT(DISTINCT area) AS areas "
        "FROM compliance_check GROUP BY owner ORDER BY owner"
    ),
)
report(
    "client_complaint_depth",
    "compliance",
    "Complaint depth by client",
    (
        "SELECT c.name AS client, COUNT(*) AS complaints, "
        "SUM(p.status = 'upheld') AS upheld, SUM(p.severity = 'high') AS high_severity, "
        "COUNT(DISTINCT p.category) AS categories FROM complaint p "
        "JOIN client c ON c.id = p.client GROUP BY c.name ORDER BY c.name"
    ),
)
