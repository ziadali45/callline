"""Entity declarations: compliance."""

from callline.specs import (
    EntitySpec,
    choice,
    count,
    date_f,
    flag,
    flow,
    ref,
    stamp_f,
    text,
)

COMPLIANCE_CHECK = EntitySpec(
    name="compliance_check",
    group="compliance",
    prefix="CCK",
    fields=(
        text("name"),
        text("area"),
        date_f("due_on"),
        text("owner"),
        text("evidence_ref", required=False),
    ),
    transitions=flow(
        "scheduled", "in_progress", "passed", "failed", "waived", in_progress=("waived",)
    ),
)

AUDIT_FINDING = EntitySpec(
    name="audit_finding",
    group="compliance",
    prefix="AUF",
    fields=(
        ref("compliance_check", "compliance_check"),
        text("title"),
        choice("severity", "low", "medium", "high", "critical"),
        date_f("found_on"),
        date_f("due_on"),
    ),
    transitions=flow("open", "in_progress", "resolved", "accepted_risk", open=("accepted_risk",)),
    validators=("date_order",),
    label_field="compliance_check",
)

DATA_REQUEST = EntitySpec(
    name="data_request",
    group="compliance",
    prefix="DAR",
    fields=(
        text("requester_ref"),
        choice("kind", "access", "erasure", "rectification", "export"),
        date_f("received_on"),
        date_f("due_on"),
    ),
    transitions=flow("received", "in_progress", "fulfilled", "rejected"),
    validators=("date_order",),
    label_field="requester_ref",
)

BREACH_INCIDENT = EntitySpec(
    name="breach_incident",
    group="compliance",
    prefix="BRI",
    fields=(
        text("title"),
        choice("severity", "low", "medium", "high", "critical"),
        stamp_f("discovered_at"),
        count("records_affected"),
        flag("notified"),
    ),
    transitions=flow("reported", "contained", "notified", "closed", reported=("closed",)),
    label_field="title",
)

CONSENT_RECORD = EntitySpec(
    name="consent_record",
    group="compliance",
    prefix="CNS",
    fields=(
        text("customer_ref"),
        text("purpose"),
        flag("granted"),
        stamp_f("captured_at"),
        text("source"),
    ),
    transitions=flow("active", "withdrawn", "expired", active=("withdrawn",)),
    label_field="customer_ref",
)

COMPLAINT = EntitySpec(
    name="complaint",
    group="compliance",
    prefix="CPL",
    fields=(
        ref("client", "client", required=False),
        text("customer_ref"),
        text("category"),
        stamp_f("received_at"),
        choice("severity", "low", "medium", "high"),
    ),
    transitions=flow(
        "received",
        "investigating",
        "upheld",
        "rejected",
        "closed",
        upheld=("closed",),
        rejected=("closed",),
    ),
    label_field="client",
)

ENTITIES = (
    COMPLIANCE_CHECK,
    AUDIT_FINDING,
    DATA_REQUEST,
    BREACH_INCIDENT,
    CONSENT_RECORD,
    COMPLAINT,
)
