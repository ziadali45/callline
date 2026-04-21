"""clients control actions, declared from entity specs."""

from callline.actions_control import declare_control_actions

declare_control_actions(
    "client",
    "contract",
    "rate_card",
    "client_invoice",
    "invoice_line",
    "credit_note",
)
