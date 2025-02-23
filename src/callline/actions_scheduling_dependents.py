"""scheduling second-edge audit guarded moves, declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "shift_audit_in_progress_guard",
    "scheduling",
    "Move a scheduled shift to in_progress with a recorded reason",
    "shift",
    allowed=("scheduled",),
    target="in_progress",
    fields=(),
    tally_queries={
        "shift_swap_records": "SELECT COUNT(*) FROM shift_swap WHERE shift = ?",
        "adherence_event_records": "SELECT COUNT(*) FROM adherence_event WHERE shift = ?",
    },
)

guarded_action(
    "shift_swap_audit_approved_guard",
    "scheduling",
    "Move a requested shift swap to approved with a recorded reason",
    "shift_swap",
    allowed=("requested",),
    target="approved",
    fields=("reason",),
    tally_queries={},
)

guarded_action(
    "absence_audit_verified_guard",
    "scheduling",
    "Move a reported absence to verified with a recorded reason",
    "absence",
    allowed=("reported",),
    target="verified",
    fields=("kind",),
    tally_queries={},
)

guarded_action(
    "leave_request_audit_approved_guard",
    "scheduling",
    "Move a requested leave request to approved with a recorded reason",
    "leave_request",
    allowed=("requested",),
    target="approved",
    fields=("kind",),
    tally_queries={},
)

guarded_action(
    "overtime_request_audit_approved_guard",
    "scheduling",
    "Move a requested overtime request to approved with a recorded reason",
    "overtime_request",
    allowed=("requested",),
    target="approved",
    fields=("reason",),
    tally_queries={},
)
