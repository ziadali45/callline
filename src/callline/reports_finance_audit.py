"""finance audit reports, declared from entity specs."""

from callline.reports_audit import declare_ageing, declare_audit, declare_trend

declare_audit(
    "budget",
    "expense_claim",
    "payroll_run",
    "timesheet",
    "bonus_award",
    "referral",
)

declare_ageing(
    "budget",
    "expense_claim",
    "payroll_run",
    "timesheet",
    "bonus_award",
    "referral",
)

declare_trend(
    "budget",
    "expense_claim",
    "payroll_run",
    "timesheet",
    "bonus_award",
    "referral",
)
