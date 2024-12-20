"""clients audit actions: guarded lifecycle moves declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "client_audit_active_guard",
    "clients",
    "Move a suspended client to active when no open dependents block it",
    "client",
    allowed=("suspended",),
    target="active",
    blockers=(
        (
            "SELECT COUNT(*) FROM contract WHERE client = ? AND status NOT IN ('ended')",
            "client_has_open_contract",
            "open contract records block this move",
        ),
        (
            "SELECT COUNT(*) FROM queue WHERE client = ? AND status NOT IN ('retired')",
            "client_has_open_queue",
            "open queue records block this move",
        ),
    ),
    fields=("name", "industry"),
    tally_queries={
        "contract_records": "SELECT COUNT(*) FROM contract WHERE client = ?",
        "queue_records": "SELECT COUNT(*) FROM queue WHERE client = ?",
    },
)

guarded_action(
    "contract_audit_ended_guard",
    "clients",
    "Move a expiring contract to ended when no open dependents block it",
    "contract",
    allowed=("expiring",),
    target="ended",
    blockers=(
        (
            "SELECT COUNT(*) FROM rate_card WHERE contract = ? AND status NOT IN ('superseded')",
            "contract_has_open_rate_card",
            "open rate card records block this move",
        ),
        (
            "SELECT COUNT(*) FROM client_invoice WHERE contract = ? AND status NOT IN ('void')",
            "contract_has_open_client_invoice",
            "open client invoice records block this move",
        ),
    ),
    fields=("name",),
    tally_queries={
        "rate_card_records": "SELECT COUNT(*) FROM rate_card WHERE contract = ?",
        "client_invoice_records": "SELECT COUNT(*) FROM client_invoice WHERE contract = ?",
    },
)

guarded_action(
    "rate_card_audit_superseded_guard",
    "clients",
    "Move a active rate card to superseded with a recorded reason",
    "rate_card",
    allowed=("active",),
    target="superseded",
    fields=("name",),
    tally_queries={},
)

guarded_action(
    "client_invoice_audit_void_guard",
    "clients",
    "Move a paid client invoice to void when no open dependents block it",
    "client_invoice",
    allowed=("paid",),
    target="void",
    blockers=(
        (
            "SELECT COUNT(*) FROM invoice_line WHERE invoice = ? AND status NOT IN ('void')",
            "client_invoice_has_open_invoice_line",
            "open invoice line records block this move",
        ),
        (
            "SELECT COUNT(*) FROM credit_note WHERE invoice = ? AND status NOT IN ('void')",
            "client_invoice_has_open_credit_note",
            "open credit note records block this move",
        ),
    ),
    fields=(),
    tally_queries={
        "invoice_line_records": "SELECT COUNT(*) FROM invoice_line WHERE invoice = ?",
        "credit_note_records": "SELECT COUNT(*) FROM credit_note WHERE invoice = ?",
    },
)

guarded_action(
    "invoice_line_audit_void_guard",
    "clients",
    "Move a open invoice line to void with a recorded reason",
    "invoice_line",
    allowed=("open",),
    target="void",
    fields=("description",),
    tally_queries={},
)

guarded_action(
    "credit_note_audit_void_guard",
    "clients",
    "Move a applied credit note to void with a recorded reason",
    "credit_note",
    allowed=("applied",),
    target="void",
    fields=("reason",),
    tally_queries={},
)
