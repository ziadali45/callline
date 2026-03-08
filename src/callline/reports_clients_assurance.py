"""clients assurance reports, declared from entity specs."""

from callline.reports_assurance import declare_assurance_reports

declare_assurance_reports(
    "client",
    "contract",
    "rate_card",
    "client_invoice",
    "invoice_line",
    "credit_note",
)
