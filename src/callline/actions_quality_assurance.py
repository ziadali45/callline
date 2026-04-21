"""quality assurance actions, declared from entity specs."""

from callline.actions_assurance import declare_assurance_actions

declare_assurance_actions(
    "qa_criterion",
    "qa_evaluation",
    "coaching_session",
    "training_course",
    "training_enrollment",
    "performance_review",
)
