"""compliance control actions, declared from entity specs."""

from callline.actions_control import declare_control_actions

declare_control_actions(
    "compliance_check",
    "audit_finding",
    "data_request",
    "breach_incident",
    "consent_record",
    "complaint",
)
