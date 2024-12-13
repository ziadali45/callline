"""Exact-figure scenarios for quality depth reports."""

import callline.reports_quality_depth  # noqa: F401
from harness import assert_reports_empty_quiet, named_agent, report_result, row_tuples, walk_record

REPORT_NAMES = [
    "criterion_critical_load",
    "evaluator_score_load",
    "coaching_coach_load",
    "course_skill_fill",
    "enrollment_course_load",
    "review_reviewer_load",
    "agent_quality_view",
    "evaluator_dispute_view",
]


def test_empty_quiet(store):
    assert_reports_empty_quiet(store, REPORT_NAMES, "2026-02-15")


def test_reports_exact(store, seeder):
    maya = named_agent(seeder, "Maya")
    eve = named_agent(seeder, "Eve")
    criterion = seeder.seed(
        "qa_criterion", name="Compliance", category="legal", weight=50, critical=True
    )
    walk_record(store, "qa_criterion", criterion, "active")
    evaluation = seeder.seed("qa_evaluation", agent=maya["id"], evaluator=eve["id"], score=90)
    walk_record(store, "qa_evaluation", evaluation, "submitted", "calibrated", "final")
    session = seeder.seed(
        "coaching_session",
        agent=maya["id"],
        coach=eve["id"],
        topic="empathy",
        scheduled_at="2026-02-10T09:00:00+00:00",
    )
    walk_record(store, "coaching_session", session, "completed")
    course = seeder.seed(
        "training_course", name="De-escalation", category="skills", capacity=12, duration_hours=4
    )
    walk_record(store, "training_course", course, "open", "running")
    enrollment = seeder.seed("training_enrollment", course=course["id"], agent=maya["id"], score=80)
    walk_record(store, "training_enrollment", enrollment, "attending", "passed")
    review = seeder.seed("performance_review", agent=maya["id"], reviewer=eve["id"], rating=4)
    walk_record(store, "performance_review", review, "shared", "acknowledged")
    assert report_result(store, "criterion_critical_load")["rows"][0]["total_weight"] == 50
    assert report_result(store, "evaluator_score_load")["rows"][0]["avg_score_x100"] == 9000
    assert report_result(store, "coaching_coach_load")["rows"][0]["completed"] == 1
    assert report_result(store, "course_skill_fill")["rows"][0]["capacity"] == 12
    assert report_result(store, "enrollment_course_load")["rows"][0]["passed"] == 1
    assert report_result(store, "review_reviewer_load")["rows"][0]["avg_rating_x100"] == 400
    assert row_tuples(
        report_result(store, "agent_quality_view"), "agent evaluations coaching enrollments reviews"
    ) == [("Maya", 1, 1, 1, 1)]
    assert report_result(store, "evaluator_dispute_view")["rows"][0]["dispute_bp"] == 0
