"""scheduling control reports, declared from entity specs."""

from callline.reports_control import declare_control_reports

declare_control_reports(
    "shift",
    "shift_swap",
    "absence",
    "leave_request",
    "overtime_request",
    "holiday",
)
