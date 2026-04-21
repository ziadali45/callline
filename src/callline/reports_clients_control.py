"""clients control reports, declared from entity specs."""

from callline.reports_control import declare_control_reports

declare_control_reports(
    "client",
    "contract",
    "rate_card",
    "client_invoice",
    "invoice_line",
    "credit_note",
)
