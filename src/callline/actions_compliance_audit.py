"""compliance audit actions: guarded lifecycle moves declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "compliance_check_audit_waived_guard",
    "compliance",
    "Move a failed compliance check to waived when no open dependents block it",
    "compliance_check",
    allowed=("failed",),
    target="waived",
    blockers=(
        (
            "SELECT COUNT(*) FROM audit_finding WHERE compliance_check = ? AND "
            "status NOT IN ('accepted_risk')",
            "compliance_check_has_open_audit_finding",
            "open audit finding records block this move",
        ),
    ),
    fields=("name", "area"),
    tally_queries={
        "audit_finding_records": "SELECT COUNT(*) FROM audit_finding WHERE compliance_check = ?"
    },
)

guarded_action(
    "audit_finding_audit_accepted_risk_guard",
    "compliance",
    "Move a resolved audit finding to accepted_risk with a recorded reason",
    "audit_finding",
    allowed=("resolved",),
    target="accepted_risk",
    fields=("title", "severity"),
    tally_queries={},
)

guarded_action(
    "data_request_audit_rejected_guard",
    "compliance",
    "Move a fulfilled data request to rejected with a recorded reason",
    "data_request",
    allowed=("fulfilled",),
    target="rejected",
    fields=("requester_ref", "kind"),
    tally_queries={},
)

guarded_action(
    "breach_incident_audit_closed_guard",
    "compliance",
    "Move a notified breach incident to closed with a recorded reason",
    "breach_incident",
    allowed=("notified",),
    target="closed",
    fields=("title", "severity"),
    tally_queries={},
)

guarded_action(
    "consent_record_audit_expired_guard",
    "compliance",
    "Move a withdrawn consent record to expired with a recorded reason",
    "consent_record",
    allowed=("withdrawn",),
    target="expired",
    fields=("customer_ref", "purpose"),
    tally_queries={},
)

guarded_action(
    "complaint_audit_closed_guard",
    "compliance",
    "Move a rejected complaint to closed with a recorded reason",
    "complaint",
    allowed=("rejected",),
    target="closed",
    fields=("customer_ref", "category"),
    tally_queries={},
)
