"""scheduling audit reports, declared from entity specs."""

from callline.reports_audit import declare_ageing, declare_audit, declare_trend

declare_audit(
    "shift",
    "shift_swap",
    "absence",
    "leave_request",
    "overtime_request",
    "holiday",
)

declare_ageing(
    "shift",
    "shift_swap",
    "absence",
    "leave_request",
    "overtime_request",
    "holiday",
)

declare_trend(
    "shift",
    "shift_swap",
    "absence",
    "leave_request",
    "overtime_request",
    "holiday",
)
