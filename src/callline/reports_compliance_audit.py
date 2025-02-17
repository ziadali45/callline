"""compliance audit reports, declared from entity specs."""

from callline.reports_audit import declare_audit

declare_audit(
    "compliance_check",
    "audit_finding",
    "data_request",
    "breach_incident",
    "consent_record",
    "complaint",
)
