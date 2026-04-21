"""finance control reports, declared from entity specs."""

from callline.reports_control import declare_control_reports

declare_control_reports(
    "budget",
    "expense_claim",
    "payroll_run",
    "timesheet",
    "bonus_award",
    "referral",
)
