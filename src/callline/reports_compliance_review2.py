"""Compliance second review reports: owner, severity, and consent views.

Due horizons compare check dates with the caller as-of date; breach
record totals stay exact per severity.
"""

from callline.reports_engine import report

report(
    "compliance_owner_load_review",
    "compliance",
    "Compliance checks per owner",
    (
        "SELECT owner, COUNT(*) AS checks, SUM(status = 'passed') AS passed, "
        "SUM(status = 'failed') AS failed, SUM(status = 'in_progress') AS "
        "in_progress, MIN(due_on) AS earliest_due FROM compliance_check GROUP BY "
        "owner ORDER BY checks DESC, owner"
    ),
    alert=("failed", 0),
)

report(
    "finding_severity_age_review",
    "compliance",
    "Audit findings by severity",
    (
        "SELECT severity, COUNT(*) AS findings, SUM(status = 'resolved') AS resolved, "
        "SUM(status IN ('open','in_progress')) AS open_findings, MIN(found_on) AS "
        "first_found, MIN(due_on) AS earliest_due FROM audit_finding GROUP BY "
        "severity ORDER BY severity"
    ),
)

report(
    "data_request_type_mix_review",
    "compliance",
    "Data requests by kind",
    (
        "SELECT kind, COUNT(*) AS requests, SUM(status = 'fulfilled') AS fulfilled, "
        "SUM(status = 'in_progress') AS in_progress, MIN(due_on) AS earliest_due FROM "
        "data_request GROUP BY kind ORDER BY kind"
    ),
)

report(
    "breach_severity_records_review",
    "compliance",
    "Breach records affected by severity",
    (
        "SELECT severity, COUNT(*) AS incidents, SUM(records_affected) AS "
        "records_affected, SUM(notified) AS notified, SUM(status = 'closed') AS "
        "closed FROM breach_incident GROUP BY severity ORDER BY records_affected "
        "DESC, severity"
    ),
)

report(
    "consent_purpose_source_review",
    "compliance",
    "Consent records by purpose and source",
    (
        "SELECT purpose, source, COUNT(*) AS records, SUM(granted) AS granted, "
        "SUM(status = 'withdrawn') AS withdrawn FROM consent_record GROUP BY purpose, "
        "source ORDER BY purpose, source"
    ),
)

report(
    "complaint_client_severity_review",
    "compliance",
    "Complaints per client and severity",
    (
        "SELECT c.code AS client, p.severity AS severity, COUNT(*) AS complaints, "
        "SUM(p.status = 'closed') AS closed, SUM(p.status = 'upheld') AS upheld FROM "
        "complaint p JOIN client c ON c.id = p.client GROUP BY c.id, p.severity ORDER "
        "BY complaints DESC, c.code, p.severity"
    ),
)
