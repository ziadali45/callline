"""finance audit actions: guarded lifecycle moves declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "budget_audit_closed_guard",
    "finance",
    "Move a active budget to closed with a recorded reason",
    "budget",
    allowed=("active",),
    target="closed",
    fields=("name", "owner"),
    tally_queries={},
)

guarded_action(
    "expense_claim_audit_paid_guard",
    "finance",
    "Move a rejected expense claim to paid with a recorded reason",
    "expense_claim",
    allowed=("rejected",),
    target="paid",
    fields=("category", "description"),
    tally_queries={},
)

guarded_action(
    "payroll_run_audit_paid_guard",
    "finance",
    "Move a approved payroll run to paid with a recorded reason",
    "payroll_run",
    allowed=("approved",),
    target="paid",
    fields=(),
    tally_queries={},
)

guarded_action(
    "timesheet_audit_paid_guard",
    "finance",
    "Move a approved timesheet to paid with a recorded reason",
    "timesheet",
    allowed=("approved",),
    target="paid",
    fields=(),
    tally_queries={},
)

guarded_action(
    "bonus_award_audit_rejected_guard",
    "finance",
    "Move a paid bonus award to rejected with a recorded reason",
    "bonus_award",
    allowed=("paid",),
    target="rejected",
    fields=("reason",),
    tally_queries={},
)

guarded_action(
    "referral_audit_rejected_guard",
    "finance",
    "Move a bonus_paid referral to rejected with a recorded reason",
    "referral",
    allowed=("bonus_paid",),
    target="rejected",
    fields=("candidate_name", "candidate_email"),
    tally_queries={},
)
