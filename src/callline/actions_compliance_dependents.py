"""compliance second-edge audit guarded moves, declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "compliance_check_audit_in_progress_guard",
    "compliance",
    "Move a scheduled compliance check to in_progress with a recorded reason",
    "compliance_check",
    allowed=("scheduled",),
    target="in_progress",
    fields=("name", "area"),
    tally_queries={
        "audit_finding_records": "SELECT COUNT(*) FROM audit_finding WHERE compliance_check = ?"
    },
)

guarded_action(
    "audit_finding_audit_in_progress_guard",
    "compliance",
    "Move a open audit finding to in_progress with a recorded reason",
    "audit_finding",
    allowed=("open",),
    target="in_progress",
    fields=("title", "severity"),
    tally_queries={},
)

guarded_action(
    "data_request_audit_in_progress_guard",
    "compliance",
    "Move a received data request to in_progress with a recorded reason",
    "data_request",
    allowed=("received",),
    target="in_progress",
    fields=("requester_ref", "kind"),
    tally_queries={},
)

guarded_action(
    "breach_incident_audit_contained_guard",
    "compliance",
    "Move a reported breach incident to contained with a recorded reason",
    "breach_incident",
    allowed=("reported",),
    target="contained",
    fields=("title", "severity"),
    tally_queries={},
)

guarded_action(
    "consent_record_audit_withdrawn_guard",
    "compliance",
    "Move a active consent record to withdrawn with a recorded reason",
    "consent_record",
    allowed=("active",),
    target="withdrawn",
    fields=("customer_ref", "purpose"),
    tally_queries={},
)

guarded_action(
    "complaint_audit_investigating_guard",
    "compliance",
    "Move a received complaint to investigating with a recorded reason",
    "complaint",
    allowed=("received",),
    target="investigating",
    fields=("customer_ref", "category"),
    tally_queries={},
)
