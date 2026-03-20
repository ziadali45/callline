"""finance assurance actions, declared from entity specs."""

from callline.actions_assurance import declare_assurance_actions

declare_assurance_actions(
    "budget",
    "expense_claim",
    "payroll_run",
    "timesheet",
    "bonus_award",
    "referral",
)
