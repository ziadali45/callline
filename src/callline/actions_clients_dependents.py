"""clients second-edge audit guarded moves, declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "contract_audit_active_guard",
    "clients",
    "Move a draft contract to active with a recorded reason",
    "contract",
    allowed=("draft",),
    target="active",
    fields=("name",),
    tally_queries={
        "rate_card_records": "SELECT COUNT(*) FROM rate_card WHERE contract = ?",
        "client_invoice_records": "SELECT COUNT(*) FROM client_invoice WHERE contract = ?",
    },
)

guarded_action(
    "rate_card_audit_active_guard",
    "clients",
    "Move a draft rate card to active with a recorded reason",
    "rate_card",
    allowed=("draft",),
    target="active",
    fields=("name",),
    tally_queries={},
)

guarded_action(
    "client_invoice_audit_issued_guard",
    "clients",
    "Move a draft client invoice to issued with a recorded reason",
    "client_invoice",
    allowed=("draft",),
    target="issued",
    fields=(),
    tally_queries={
        "invoice_line_records": "SELECT COUNT(*) FROM invoice_line WHERE invoice = ?",
        "credit_note_records": "SELECT COUNT(*) FROM credit_note WHERE invoice = ?",
    },
)

guarded_action(
    "credit_note_audit_issued_guard",
    "clients",
    "Move a draft credit note to issued with a recorded reason",
    "credit_note",
    allowed=("draft",),
    target="issued",
    fields=("reason",),
    tally_queries={},
)
