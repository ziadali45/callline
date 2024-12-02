"""Report declarations: compliance."""

from callline.reports_engine import report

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
    "data_requests_overdue",
    "compliance",
    "Overdue data requests",
    (
        "SELECT code, kind, due_on FROM data_request WHERE status IN "
        "('received','in_progress') AND due_on < :as_of ORDER BY due_on "
    ),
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
    "consent_coverage",
    "compliance",
    "Consent records by purpose and status",
    (
        "SELECT purpose, status, COUNT(*) AS records FROM consent_record GROUP BY "
        "purpose, status ORDER BY records DESC "
    ),
)
