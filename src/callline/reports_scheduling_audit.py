"""scheduling audit reports, declared from entity specs."""

from callline.reports_audit import declare_audit

declare_audit(
    "shift",
    "shift_swap",
    "absence",
    "leave_request",
    "overtime_request",
    "holiday",
)
