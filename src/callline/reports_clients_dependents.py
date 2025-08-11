"""clients dependent and parent-context audit reports, derived."""

from callline.reports_dependents import declare_dependents, declare_parent_context

declare_dependents(
    "client",
    "contract",
    "client_invoice",
)

declare_parent_context(
    "contract",
    "rate_card",
    "client_invoice",
    "invoice_line",
    "credit_note",
)
