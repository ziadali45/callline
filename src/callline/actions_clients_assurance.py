"""clients assurance actions, declared from entity specs."""

from callline.actions_assurance import declare_assurance_actions

declare_assurance_actions(
    "client",
    "contract",
    "rate_card",
    "client_invoice",
    "invoice_line",
    "credit_note",
)
