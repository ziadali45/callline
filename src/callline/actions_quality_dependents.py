"""quality second-edge audit guarded moves, declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "qa_criterion_audit_active_guard",
    "quality",
    "Move a draft qa criterion to active with a recorded reason",
    "qa_criterion",
    allowed=("draft",),
    target="active",
    fields=("name", "category"),
    tally_queries={},
)

guarded_action(
    "qa_evaluation_audit_submitted_guard",
    "quality",
    "Move a draft qa evaluation to submitted with a recorded reason",
    "qa_evaluation",
    allowed=("draft",),
    target="submitted",
    fields=("notes_summary",),
    tally_queries={},
)

guarded_action(
    "coaching_session_audit_completed_guard",
    "quality",
    "Move a scheduled coaching session to completed with a recorded reason",
    "coaching_session",
    allowed=("scheduled",),
    target="completed",
    fields=("topic", "outcome"),
    tally_queries={},
)

guarded_action(
    "training_course_audit_open_guard",
    "quality",
    "Move a draft training course to open with a recorded reason",
    "training_course",
    allowed=("draft",),
    target="open",
    fields=("name", "category"),
    tally_queries={
        "training_enrollment_records": "SELECT COUNT(*) FROM training_enrollment WHERE course = ?"
    },
)

guarded_action(
    "training_enrollment_audit_attending_guard",
    "quality",
    "Move a enrolled training enrollment to attending with a recorded reason",
    "training_enrollment",
    allowed=("enrolled",),
    target="attending",
    fields=(),
    tally_queries={},
)

guarded_action(
    "performance_review_audit_shared_guard",
    "quality",
    "Move a draft performance review to shared with a recorded reason",
    "performance_review",
    allowed=("draft",),
    target="shared",
    fields=(),
    tally_queries={},
)
