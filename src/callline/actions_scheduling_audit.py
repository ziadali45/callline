"""scheduling audit actions: guarded lifecycle moves declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "shift_audit_cancelled_guard",
    "scheduling",
    "Move a missed shift to cancelled when no open dependents block it",
    "shift",
    allowed=("missed",),
    target="cancelled",
    blockers=(
        (
            "SELECT COUNT(*) FROM shift_swap WHERE shift = ? AND status NOT IN "
            "('completed','rejected')",
            "shift_has_open_shift_swap",
            "open shift swap records block this move",
        ),
        (
            "SELECT COUNT(*) FROM adherence_event WHERE shift = ? AND status NOT IN ('confirmed')",
            "shift_has_open_adherence_event",
            "open adherence event records block this move",
        ),
    ),
    fields=(),
    tally_queries={
        "shift_swap_records": "SELECT COUNT(*) FROM shift_swap WHERE shift = ?",
        "adherence_event_records": "SELECT COUNT(*) FROM adherence_event WHERE shift = ?",
    },
)

guarded_action(
    "shift_swap_audit_rejected_guard",
    "scheduling",
    "Move a approved shift swap to rejected with a recorded reason",
    "shift_swap",
    allowed=("approved",),
    target="rejected",
    fields=("reason",),
    tally_queries={},
)

guarded_action(
    "absence_audit_closed_guard",
    "scheduling",
    "Move a verified absence to closed with a recorded reason",
    "absence",
    allowed=("verified",),
    target="closed",
    fields=("kind",),
    tally_queries={},
)

guarded_action(
    "leave_request_audit_taken_guard",
    "scheduling",
    "Move a rejected leave request to taken with a recorded reason",
    "leave_request",
    allowed=("rejected",),
    target="taken",
    fields=("kind",),
    tally_queries={},
)

guarded_action(
    "overtime_request_audit_worked_guard",
    "scheduling",
    "Move a rejected overtime request to worked with a recorded reason",
    "overtime_request",
    allowed=("rejected",),
    target="worked",
    fields=("reason",),
    tally_queries={},
)

guarded_action(
    "holiday_audit_observed_guard",
    "scheduling",
    "Move a declared holiday to observed with a recorded reason",
    "holiday",
    allowed=("declared",),
    target="observed",
    fields=("name",),
    tally_queries={},
)
