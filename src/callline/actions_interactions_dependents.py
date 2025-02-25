"""interactions second-edge audit guarded moves, declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "call_audit_ringing_guard",
    "interactions",
    "Move a queued call to ringing with a recorded reason",
    "call",
    allowed=("queued",),
    target="ringing",
    fields=("caller_number",),
    tally_queries={
        "survey_response_records": "SELECT COUNT(*) FROM survey_response WHERE call = ?",
        "qa_evaluation_records": "SELECT COUNT(*) FROM qa_evaluation WHERE call = ?",
    },
)

guarded_action(
    "interaction_audit_pending_guard",
    "interactions",
    "Move a open interaction to pending with a recorded reason",
    "interaction",
    allowed=("open",),
    target="pending",
    fields=("channel", "customer_ref"),
    tally_queries={},
)

guarded_action(
    "callback_audit_due_guard",
    "interactions",
    "Move a scheduled callback to due with a recorded reason",
    "callback",
    allowed=("scheduled",),
    target="due",
    fields=("phone_number", "reason"),
    tally_queries={},
)

guarded_action(
    "ticket_audit_assigned_guard",
    "interactions",
    "Move a open ticket to assigned with a recorded reason",
    "ticket",
    allowed=("open",),
    target="assigned",
    fields=("subject", "priority"),
    tally_queries={"escalation_records": "SELECT COUNT(*) FROM escalation WHERE ticket = ?"},
)

guarded_action(
    "escalation_audit_acknowledged_guard",
    "interactions",
    "Move a raised escalation to acknowledged with a recorded reason",
    "escalation",
    allowed=("raised",),
    target="acknowledged",
    fields=("reason",),
    tally_queries={},
)

guarded_action(
    "survey_response_audit_reviewed_guard",
    "interactions",
    "Move a received survey response to reviewed with a recorded reason",
    "survey_response",
    allowed=("received",),
    target="reviewed",
    fields=("comment",),
    tally_queries={},
)
