"""quality audit actions: guarded lifecycle moves declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "qa_criterion_audit_retired_guard",
    "quality",
    "Move a active qa criterion to retired with a recorded reason",
    "qa_criterion",
    allowed=("active",),
    target="retired",
    fields=("name", "category"),
    tally_queries={},
)

guarded_action(
    "qa_evaluation_audit_calibrated_guard",
    "quality",
    "Move a disputed qa evaluation to calibrated with a recorded reason",
    "qa_evaluation",
    allowed=("disputed",),
    target="calibrated",
    fields=("notes_summary",),
    tally_queries={},
)

guarded_action(
    "coaching_session_audit_cancelled_guard",
    "quality",
    "Move a missed coaching session to cancelled with a recorded reason",
    "coaching_session",
    allowed=("missed",),
    target="cancelled",
    fields=("topic", "outcome"),
    tally_queries={},
)

guarded_action(
    "training_course_audit_archived_guard",
    "quality",
    "Move a completed training course to archived when no open dependents block it",
    "training_course",
    allowed=("completed",),
    target="archived",
    blockers=(
        (
            "SELECT COUNT(*) FROM training_enrollment WHERE course = ? AND status "
            "NOT IN ('dropped')",
            "training_course_has_open_training_enrollment",
            "open training enrollment records block this move",
        ),
    ),
    fields=("name", "category"),
    tally_queries={
        "training_enrollment_records": "SELECT COUNT(*) FROM training_enrollment WHERE course = ?"
    },
)

guarded_action(
    "training_enrollment_audit_dropped_guard",
    "quality",
    "Move a failed training enrollment to dropped with a recorded reason",
    "training_enrollment",
    allowed=("failed",),
    target="dropped",
    fields=(),
    tally_queries={},
)

guarded_action(
    "performance_review_audit_closed_guard",
    "quality",
    "Move a acknowledged performance review to closed with a recorded reason",
    "performance_review",
    allowed=("acknowledged",),
    target="closed",
    fields=(),
    tally_queries={},
)
