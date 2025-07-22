"""compliance audit reports, declared from entity specs."""

from callline.reports_audit import declare_ageing, declare_audit, declare_trend
from callline.reports_profile import declare_profile

declare_audit(
    "compliance_check",
    "audit_finding",
    "data_request",
    "breach_incident",
    "consent_record",
    "complaint",
)

declare_ageing(
    "compliance_check",
    "audit_finding",
    "data_request",
    "breach_incident",
    "consent_record",
    "complaint",
)

declare_trend(
    "compliance_check",
    "audit_finding",
    "data_request",
    "breach_incident",
    "consent_record",
    "complaint",
)

declare_profile(
    "compliance_check",
    "audit_finding",
    "data_request",
    "breach_incident",
    "consent_record",
    "complaint",
)
