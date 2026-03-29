"""compliance control reports, declared from entity specs."""

from callline.reports_control import declare_control_reports

declare_control_reports(
    "compliance_check",
    "audit_finding",
    "data_request",
    "breach_incident",
    "consent_record",
    "complaint",
)
