"""quality control reports, declared from entity specs."""

from callline.reports_control import declare_control_reports

declare_control_reports(
    "qa_criterion",
    "qa_evaluation",
    "coaching_session",
    "training_course",
    "training_enrollment",
    "performance_review",
)
