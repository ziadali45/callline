"""Report declarations: compliance."""

from callline.reports_engine import declare
from callline.specs import ReportSpec

declare(
    ReportSpec(
        name="checks_by_status",
        group="compliance",
        title="Compliance checks by status",
        sql=(
            "SELECT status, COUNT(*) AS checks FROM compliance_check GROUP BY status "
            "ORDER BY status "
        ),
    )
)

declare(
    ReportSpec(
        name="findings_by_severity",
        group="compliance",
        title="Open audit findings by severity",
        sql=(
            "SELECT severity, COUNT(*) AS findings FROM audit_finding WHERE status IN "
            "('open','in_progress') GROUP BY severity ORDER BY findings DESC "
        ),
        alert_column="findings",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="data_requests_open",
        group="compliance",
        title="Open data requests by kind",
        sql=(
            "SELECT kind, COUNT(*) AS requests FROM data_request WHERE status IN "
            "('received','in_progress') GROUP BY kind ORDER BY requests DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="data_requests_overdue",
        group="compliance",
        title="Overdue data requests",
        sql=(
            "SELECT code, kind, due_on FROM data_request WHERE status IN "
            "('received','in_progress') AND due_on < :as_of ORDER BY due_on "
        ),
    )
)

declare(
    ReportSpec(
        name="breaches_by_severity",
        group="compliance",
        title="Breach incidents by severity",
        sql=(
            "SELECT severity, COUNT(*) AS incidents, SUM(records_affected) AS records "
            "FROM breach_incident GROUP BY severity ORDER BY records DESC "
        ),
        alert_column="records",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="consent_by_purpose",
        group="compliance",
        title="Active consent by purpose",
        sql=(
            "SELECT purpose, COUNT(*) AS records FROM consent_record WHERE status = "
            "'active' AND granted = 1 GROUP BY purpose ORDER BY records DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="complaints_by_category",
        group="compliance",
        title="Complaints by category",
        sql=(
            "SELECT category, COUNT(*) AS complaints FROM complaint WHERE status NOT "
            "IN ('closed') GROUP BY category ORDER BY complaints DESC "
        ),
        alert_column="complaints",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="checks_due",
        group="compliance",
        title="Compliance checks due by a date",
        sql=(
            "SELECT name, area, due_on, owner FROM compliance_check WHERE status IN "
            "('scheduled','in_progress') AND due_on <= :until ORDER BY due_on "
        ),
    )
)

declare(
    ReportSpec(
        name="open_findings_by_severity",
        group="compliance",
        title="Open audit findings by severity",
        sql=(
            "SELECT severity, COUNT(*) AS findings FROM audit_finding WHERE "
            "status IN ('open','in_progress') GROUP BY severity ORDER BY findings "
            "DESC "
        ),
        alert_column="findings",
        alert_above=5,
    )
)

declare(
    ReportSpec(
        name="consent_coverage",
        group="compliance",
        title="Consent records by purpose and status",
        sql=(
            "SELECT purpose, status, COUNT(*) AS records FROM consent_record "
            "GROUP BY purpose, status ORDER BY records DESC "
        ),
    )
)
