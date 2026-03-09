"""scheduling assurance reports, declared from entity specs."""

from callline.reports_assurance import declare_assurance_reports

declare_assurance_reports(
    "shift",
    "shift_swap",
    "absence",
    "leave_request",
    "overtime_request",
    "holiday",
)
