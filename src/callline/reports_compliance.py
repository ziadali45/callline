"""Report declarations: compliance."""

from callline.reports_engine import report

report(
    "checks_by_status",
    "compliance",
    "Compliance checks by status",
    ("SELECT status, COUNT(*) AS checks FROM compliance_check GROUP BY status ORDER BY status "),
)

report(
    "findings_by_severity",
    "compliance",
    "Open audit findings by severity",
    (
        "SELECT severity, COUNT(*) AS findings FROM audit_finding WHERE status IN "
        "('open','in_progress') GROUP BY severity ORDER BY findings DESC "
    ),
    alert=("findings", 0),
)

report(
    "data_requests_open",
    "compliance",
    "Open data requests by kind",
    (
        "SELECT kind, COUNT(*) AS requests FROM data_request WHERE status IN "
        "('received','in_progress') GROUP BY kind ORDER BY requests DESC "
    ),
)

report(
    "data_requests_overdue",
    "compliance",
    "Overdue data requests",
    (
        "SELECT code, kind, due_on FROM data_request WHERE status IN "
        "('received','in_progress') AND due_on < :as_of ORDER BY due_on "
    ),
)

report(
    "breaches_by_severity",
    "compliance",
    "Breach incidents by severity",
    (
        "SELECT severity, COUNT(*) AS incidents, SUM(records_affected) AS records "
        "FROM breach_incident GROUP BY severity ORDER BY records DESC "
    ),
    alert=("records", 0),
)

report(
    "consent_by_purpose",
    "compliance",
    "Active consent by purpose",
    (
        "SELECT purpose, COUNT(*) AS records FROM consent_record WHERE status = "
        "'active' AND granted = 1 GROUP BY purpose ORDER BY records DESC "
    ),
)

report(
    "complaints_by_category",
    "compliance",
    "Complaints by category",
    (
        "SELECT category, COUNT(*) AS complaints FROM complaint WHERE status NOT IN "
        "('closed') GROUP BY category ORDER BY complaints DESC "
    ),
    alert=("complaints", 0),
)

report(
    "checks_due",
    "compliance",
    "Compliance checks due by a date",
    (
        "SELECT name, area, due_on, owner FROM compliance_check WHERE status IN "
        "('scheduled','in_progress') AND due_on <= :until ORDER BY due_on "
    ),
)

report(
    "open_findings_by_severity",
    "compliance",
    "Open audit findings by severity",
    (
        "SELECT severity, COUNT(*) AS findings FROM audit_finding WHERE status IN "
        "('open','in_progress') GROUP BY severity ORDER BY findings DESC "
    ),
    alert=("findings", 5),
)

report(
    "consent_coverage",
    "compliance",
    "Consent records by purpose and status",
    (
        "SELECT purpose, status, COUNT(*) AS records FROM consent_record GROUP BY "
        "purpose, status ORDER BY records DESC "
    ),
)
