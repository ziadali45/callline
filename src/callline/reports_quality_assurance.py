"""quality assurance reports, declared from entity specs."""

from callline.reports_assurance import declare_assurance_reports

declare_assurance_reports(
    "qa_criterion",
    "qa_evaluation",
    "coaching_session",
    "training_course",
    "training_enrollment",
    "performance_review",
)
