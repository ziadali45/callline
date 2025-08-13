"""finance dependent and parent-context audit reports, derived."""

from callline.reports_dependents import declare_dependents, declare_parent_context

declare_parent_context(
    "expense_claim",
    "timesheet",
    "bonus_award",
    "referral",
)
