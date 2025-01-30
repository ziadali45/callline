"""clients audit reports, declared from entity specs."""

from callline.reports_audit import declare_audit

declare_audit(
    "client",
    "contract",
    "rate_card",
    "client_invoice",
    "invoice_line",
    "credit_note",
)
