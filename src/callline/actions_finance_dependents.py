"""finance second-edge audit guarded moves, declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "budget_audit_approved_guard",
    "finance",
    "Move a draft budget to approved with a recorded reason",
    "budget",
    allowed=("draft",),
    target="approved",
    fields=("name", "owner"),
    tally_queries={},
)

guarded_action(
    "expense_claim_audit_approved_guard",
    "finance",
    "Move a submitted expense claim to approved with a recorded reason",
    "expense_claim",
    allowed=("submitted",),
    target="approved",
    fields=("category", "description"),
    tally_queries={},
)

guarded_action(
    "payroll_run_audit_calculated_guard",
    "finance",
    "Move a draft payroll run to calculated with a recorded reason",
    "payroll_run",
    allowed=("draft",),
    target="calculated",
    fields=(),
    tally_queries={},
)

guarded_action(
    "timesheet_audit_submitted_guard",
    "finance",
    "Move a open timesheet to submitted with a recorded reason",
    "timesheet",
    allowed=("open",),
    target="submitted",
    fields=(),
    tally_queries={},
)

guarded_action(
    "bonus_award_audit_approved_guard",
    "finance",
    "Move a nominated bonus award to approved with a recorded reason",
    "bonus_award",
    allowed=("nominated",),
    target="approved",
    fields=("reason",),
    tally_queries={},
)

guarded_action(
    "referral_audit_screening_guard",
    "finance",
    "Move a submitted referral to screening with a recorded reason",
    "referral",
    allowed=("submitted",),
    target="screening",
    fields=("candidate_name", "candidate_email"),
    tally_queries={},
)
