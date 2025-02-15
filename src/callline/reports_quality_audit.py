"""quality audit reports, declared from entity specs."""

from callline.reports_audit import declare_audit

declare_audit(
    "qa_criterion",
    "qa_evaluation",
    "coaching_session",
    "training_course",
    "training_enrollment",
    "performance_review",
)
