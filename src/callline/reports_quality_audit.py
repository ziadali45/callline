"""quality audit reports, declared from entity specs."""

from callline.reports_audit import declare_ageing, declare_audit, declare_trend

declare_audit(
    "qa_criterion",
    "qa_evaluation",
    "coaching_session",
    "training_course",
    "training_enrollment",
    "performance_review",
)

declare_ageing(
    "qa_criterion",
    "qa_evaluation",
    "coaching_session",
    "training_course",
    "training_enrollment",
    "performance_review",
)

declare_trend(
    "qa_criterion",
    "qa_evaluation",
    "coaching_session",
    "training_course",
    "training_enrollment",
    "performance_review",
)
