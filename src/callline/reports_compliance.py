"""Report declarations: compliance."""

from callline.reports_engine import report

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


