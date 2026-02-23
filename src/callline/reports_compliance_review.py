"""Compliance review reports: findings, requests, consent, complaints.

Overdue counts compare due dates with the caller as-of date; severity
mixes stay exact counts per declared severity.
"""

from callline.reports_engine import report

report(
    "compliance_check_load_review",
    "compliance",
    "Compliance checks by area and status",
    (
        "SELECT area, status, COUNT(*) AS checks, SUM(due_on < :as_of) AS overdue, "
        "COUNT(DISTINCT owner) AS owners, MIN(due_on) AS earliest_due FROM "
        "compliance_check GROUP BY area, status ORDER BY area, status"
    ),
)

report(
    "audit_finding_severity_review",
    "compliance",
    "Audit findings by severity and status",
    (
        "SELECT severity, status, COUNT(*) AS findings, SUM(due_on < :as_of) AS "
        "overdue, COUNT(DISTINCT compliance_check) AS checks, MIN(due_on) AS "
        "earliest_due FROM audit_finding GROUP BY severity, status ORDER BY severity, "
        "status"
    ),
    alert=("overdue", 0),
)

report(
    "data_request_horizon_review",
    "compliance",
    "Data requests by due horizon",
    (
        "SELECT CASE WHEN due_on < :as_of THEN 'overdue' WHEN due_on <= date(:as_of, "
        "'+7 days') THEN 'within_week' WHEN due_on <= date(:as_of, '+30 days') THEN "
        "'within_30d' ELSE 'later' END AS horizon, COUNT(*) AS requests, "
        "COUNT(DISTINCT kind) AS kinds, MIN(due_on) AS earliest_due FROM data_request "
        "WHERE status IN ('received','in_progress') GROUP BY horizon ORDER BY "
        "earliest_due"
    ),
)

report(
    "data_request_kind_review",
    "compliance",
    "Data requests by kind and status",
    (
        "SELECT kind, status, COUNT(*) AS requests, MIN(received_on) AS "
        "first_received, MAX(due_on) AS latest_due, SUM((unixepoch(due_on) - "
        "unixepoch(received_on)) / 86400) AS window_days FROM data_request GROUP BY "
        "kind, status ORDER BY kind, status"
    ),
)

report(
    "breach_incident_review",
    "compliance",
    "Breach incidents by severity",
    (
        "SELECT severity, COUNT(*) AS incidents, SUM(records_affected) AS "
        "records_affected, SUM(notified) AS notified, SUM(status = 'closed') AS "
        "closed, SUM(status IN ('contained','notified')) AS contained_or_notified, "
        "MAX(records_affected) AS largest_incident FROM breach_incident GROUP BY "
        "severity ORDER BY severity"
    ),
)

report(
    "consent_purpose_review",
    "compliance",
    "Consent records by purpose",
    (
        "SELECT purpose, COUNT(*) AS records, SUM(granted) AS granted, SUM(status = "
        "'active') AS active, SUM(status = 'withdrawn') AS withdrawn, SUM(status = "
        "'expired') AS expired, COUNT(DISTINCT source) AS sources FROM consent_record "
        "GROUP BY purpose ORDER BY purpose"
    ),
)

report(
    "complaint_category_review",
    "compliance",
    "Complaints by category and severity",
    (
        "SELECT category, severity, COUNT(*) AS complaints, SUM(status IN "
        "('received','investigating')) AS open_complaints, SUM(status = 'closed') AS "
        "closed, COUNT(DISTINCT client) AS clients FROM complaint GROUP BY category, "
        "severity ORDER BY category, severity"
    ),
)

report(
    "client_complaint_review",
    "compliance",
    "Complaint load per client",
    (
        "SELECT c.code AS client, c.name AS name, COUNT(p.id) AS complaints, "
        "SUM(p.status IN ('received','investigating')) AS open_complaints, "
        "SUM(p.severity = 'high') AS high_severity, MAX(p.received_at) AS "
        "latest_received FROM client c JOIN complaint p ON p.client = c.id GROUP BY "
        "c.id ORDER BY complaints DESC, c.code"
    ),
)
