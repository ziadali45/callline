"""Entity declarations: quality."""

from callline.specs import (
    EntitySpec,
    count,
    date_f,
    flag,
    flow,
    pct,
    ref,
    stamp_f,
    text,
)

QA_CRITERION = EntitySpec(
    name="qa_criterion",
    group="quality",
    prefix="QAC",
    fields=(
        text("name"),
        text("category"),
        pct("weight"),
        flag("critical"),
        text("description", required=False),
    ),
    transitions=flow("draft", "active", "retired"),
    unique=(("name",),),
)

QA_EVALUATION = EntitySpec(
    name="qa_evaluation",
    group="quality",
    prefix="QAE",
    fields=(
        ref("agent", "agent"),
        ref("evaluator", "agent"),
        ref("call", "call", required=False),
        pct("score"),
        stamp_f("evaluated_at"),
        text("notes_summary", required=False),
    ),
    transitions=flow(
        "draft",
        "submitted",
        "calibrated",
        "disputed",
        "final",
        submitted=("disputed",),
        disputed=("calibrated",),
        calibrated=("final",),
    ),
    validators=("qa_parties",),
    label_field="agent",
)

COACHING_SESSION = EntitySpec(
    name="coaching_session",
    group="quality",
    prefix="COA",
    fields=(
        ref("agent", "agent"),
        ref("coach", "agent"),
        text("topic"),
        stamp_f("scheduled_at"),
        stamp_f("completed_at", required=False),
        text("outcome", required=False),
    ),
    transitions=flow(
        "scheduled",
        "completed",
        "missed",
        "cancelled",
        scheduled=(
            "cancelled",
            "missed",
        ),
    ),
    validators=("coaching_parties",),
    label_field="agent",
)

TRAINING_COURSE = EntitySpec(
    name="training_course",
    group="quality",
    prefix="TRC",
    fields=(
        text("name"),
        text("category"),
        count("duration_hours"),
        count("capacity"),
        ref("skill", "skill", required=False),
    ),
    transitions=flow("draft", "open", "running", "completed", "archived", draft=("archived",)),
    unique=(("name",),),
)

TRAINING_ENROLLMENT = EntitySpec(
    name="training_enrollment",
    group="quality",
    prefix="TRE",
    fields=(
        ref("course", "training_course"),
        ref("agent", "agent"),
        date_f("enrolled_on"),
        pct("score", required=False),
    ),
    transitions=flow(
        "enrolled",
        "attending",
        "passed",
        "failed",
        "dropped",
        enrolled=("dropped",),
        attending=("dropped",),
    ),
    validators=("course_capacity",),
    unique=(("course", "agent"),),
    label_field="course",
)

PERFORMANCE_REVIEW = EntitySpec(
    name="performance_review",
    group="quality",
    prefix="PRV",
    fields=(
        ref("agent", "agent"),
        ref("reviewer", "agent"),
        date_f("period_start"),
        date_f("period_end"),
        count("rating", minimum=1, maximum=5),
    ),
    transitions=flow("draft", "shared", "acknowledged", "closed"),
    validators=("date_order",),
    label_field="agent",
)

ENTITIES = (
    QA_CRITERION,
    QA_EVALUATION,
    COACHING_SESSION,
    TRAINING_COURSE,
    TRAINING_ENROLLMENT,
    PERFORMANCE_REVIEW,
)
