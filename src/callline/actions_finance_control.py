"""finance control actions, declared from entity specs."""

from callline.actions_control import declare_control_actions

declare_control_actions(
    "budget",
    "expense_claim",
    "payroll_run",
    "timesheet",
    "bonus_award",
    "referral",
)
