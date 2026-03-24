"""quality control actions, declared from entity specs."""

from callline.actions_control import declare_control_actions

declare_control_actions(
    "qa_criterion",
    "qa_evaluation",
    "coaching_session",
    "training_course",
    "training_enrollment",
    "performance_review",
)
