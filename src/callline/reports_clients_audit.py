"""clients audit reports, declared from entity specs."""

from callline.reports_audit import declare_ageing, declare_audit, declare_trend
from callline.reports_profile import declare_profile
from callline.reports_profile2 import declare_profile2

declare_audit(
    "client",
    "contract",
    "rate_card",
    "client_invoice",
    "invoice_line",
    "credit_note",
)

declare_ageing(
    "client",
    "contract",
    "rate_card",
    "client_invoice",
    "invoice_line",
    "credit_note",
)

declare_trend(
    "client",
    "contract",
    "rate_card",
    "client_invoice",
    "invoice_line",
    "credit_note",
)

declare_profile(
    "client",
    "contract",
    "rate_card",
    "client_invoice",
    "invoice_line",
    "credit_note",
)

declare_profile2(
    "client",
    "contract",
    "rate_card",
    "client_invoice",
    "invoice_line",
    "credit_note",
)
