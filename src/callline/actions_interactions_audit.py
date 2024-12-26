"""interactions audit actions: guarded lifecycle moves declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "call_audit_abandoned_guard",
    "interactions",
    "Move a completed call to abandoned when no open dependents block it",
    "call",
    allowed=("completed",),
    target="abandoned",
    blockers=(
        (
            "SELECT COUNT(*) FROM survey_response WHERE call = ? AND status NOT IN ('actioned')",
            "call_has_open_survey_response",
            "open survey response records block this move",
        ),
        (
            "SELECT COUNT(*) FROM qa_evaluation WHERE call = ? AND status NOT IN ('final')",
            "call_has_open_qa_evaluation",
            "open qa evaluation records block this move",
        ),
    ),
    fields=("caller_number",),
    tally_queries={
        "survey_response_records": "SELECT COUNT(*) FROM survey_response WHERE call = ?",
        "qa_evaluation_records": "SELECT COUNT(*) FROM qa_evaluation WHERE call = ?",
    },
)

guarded_action(
    "interaction_audit_closed_guard",
    "interactions",
    "Move a resolved interaction to closed with a recorded reason",
    "interaction",
    allowed=("resolved",),
    target="closed",
    fields=("channel", "customer_ref"),
    tally_queries={},
)

guarded_action(
    "callback_audit_cancelled_guard",
    "interactions",
    "Move a failed callback to cancelled with a recorded reason",
    "callback",
    allowed=("failed",),
    target="cancelled",
    fields=("phone_number", "reason"),
    tally_queries={},
)

guarded_action(
    "ticket_audit_closed_guard",
    "interactions",
    "Move a resolved ticket to closed when no open dependents block it",
    "ticket",
    allowed=("resolved",),
    target="closed",
    blockers=(
        (
            "SELECT COUNT(*) FROM escalation WHERE ticket = ? AND status NOT IN ('resolved')",
            "ticket_has_open_escalation",
            "open escalation records block this move",
        ),
    ),
    fields=("subject", "priority"),
    tally_queries={"escalation_records": "SELECT COUNT(*) FROM escalation WHERE ticket = ?"},
)

guarded_action(
    "escalation_audit_resolved_guard",
    "interactions",
    "Move a acknowledged escalation to resolved with a recorded reason",
    "escalation",
    allowed=("acknowledged",),
    target="resolved",
    fields=("reason",),
    tally_queries={},
)

guarded_action(
    "survey_response_audit_actioned_guard",
    "interactions",
    "Move a reviewed survey response to actioned with a recorded reason",
    "survey_response",
    allowed=("reviewed",),
    target="actioned",
    fields=("comment",),
    tally_queries={},
)
