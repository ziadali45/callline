"""Variant scenario exact tests for the quality group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_quality_review_ops import seed_quality_review


def seed_quality_variant(seeder, store):
    seed_quality_review(seeder, store)

    cara = seeder.seed("agent", name="Maya", email="maya@example.test", employee_no="E-MAYA")
    quinn = seeder.seed("agent", name="Ruth", email="ruth@example.test", employee_no="E-RUTH")
    for agent in (cara, quinn):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    criterion = seeder.seed(
        "qa_criterion", name="Empathy", category="service", weight=25, critical=False
    )
    criterion2 = seeder.seed(
        "qa_criterion", name="Compliance", category="risk", weight=40, critical=True
    )
    for entry in (criterion, criterion2):
        move_record(store, "qa_criterion", entry, "active")
    queue = seeder.seed("queue", name="Quality Queue", channel="voice")
    disp = seeder.seed("disposition", name="Quality Resolved", category="support")
    call = seeder.seed(
        "call", queue=queue["id"], agent=cara["id"], disposition=disp["id"], talk_seconds=360
    )
    evaluation = seeder.seed(
        "qa_evaluation",
        agent=cara["id"],
        evaluator=quinn["id"],
        call=call["id"],
        score=88,
        evaluated_at="2026-01-14T10:00:00+00:00",
    )
    evaluation2 = seeder.seed(
        "qa_evaluation",
        agent=cara["id"],
        evaluator=quinn["id"],
        call=call["id"],
        score=74,
        evaluated_at="2026-01-14T11:00:00+00:00",
    )
    for entry in (evaluation, evaluation2):
        move_record(store, "qa_evaluation", entry, "submitted")
        move_record(store, "qa_evaluation", entry, "calibrated")
    move_record(store, "qa_evaluation", evaluation, "final")
    session = seeder.seed(
        "coaching_session",
        agent=cara["id"],
        coach=quinn["id"],
        topic="empathy",
        scheduled_at="2026-01-12T10:00:00+00:00",
        completed_at="2026-01-12T10:30:00+00:00",
        outcome="improved",
    )
    move_record(store, "coaching_session", session, "completed")
    seeder.seed(
        "coaching_session",
        agent=cara["id"],
        coach=quinn["id"],
        topic="compliance",
        scheduled_at="2026-01-22T10:00:00+00:00",
    )
    skill = seeder.seed("skill", name="Payments", category="product", certification_required=True)
    move_record(store, "skill", skill, "active")
    course = seeder.seed(
        "training_course",
        name="Payment Handling",
        category="product",
        duration_hours=12,
        capacity=8,
        skill=skill["id"],
    )
    move_record(store, "training_course", course, "open")
    move_record(store, "training_course", course, "running")
    enrollment = seeder.seed(
        "training_enrollment",
        course=course["id"],
        agent=cara["id"],
        enrolled_on="2026-01-06",
        score=93,
    )
    move_record(store, "training_enrollment", enrollment, "attending")
    move_record(store, "training_enrollment", enrollment, "passed")
    seeder.seed(
        "training_enrollment",
        course=course["id"],
        agent=quinn["id"],
        enrolled_on="2026-01-06",
        score=58,
    )
    review = seeder.seed(
        "performance_review",
        agent=cara["id"],
        reviewer=quinn["id"],
        period_start="2025-10-01",
        period_end="2025-12-31",
        rating=5,
    )
    for status in ("shared", "acknowledged", "closed"):
        move_record(store, "performance_review", review, status)
    seeder.seed(
        "performance_review",
        agent=quinn["id"],
        reviewer=cara["id"],
        period_start="2025-10-01",
        period_end="2025-12-31",
        rating=3,
    )


def test_qa_criterion_category_review_variant_exact(store, seeder):
    seed_quality_variant(seeder, store)
    expect_rows(
        report_result(store, "qa_criterion_category_review"),
        "category criteria active total_weight critical_criteria largest_weight ",
        ("closing", 1, 0, 20, 1, 20),
        ("opening", 2, 2, 40, 1, 30),
        ("risk", 1, 1, 40, 1, 40),
        ("service", 1, 1, 25, 0, 25),
    )


def test_qa_evaluator_volume_review_variant_exact(store, seeder):
    seed_quality_variant(seeder, store)
    expect_rows(
        report_result(store, "qa_evaluator_volume_review"),
        "evaluator evaluations score_total avg_score finalised ",
        ("AGT-0003", 3, 220, 73, 1),
        ("AGT-0005", 2, 162, 81, 1),
        ("AGT-0001", 1, 80, 80, 0),
    )


def test_coaching_topic_review_variant_exact(store, seeder):
    seed_quality_variant(seeder, store)
    expect_rows(
        report_result(store, "coaching_topic_review"),
        "topic sessions completed scheduled agents coaches ",
        ("accuracy", 1, 1, 0, 1, 1),
        ("compliance", 1, 0, 1, 1, 1),
        ("empathy", 2, 2, 0, 2, 2),
        ("pace", 1, 0, 1, 1, 1),
    )


def test_course_category_capacity_review_variant_exact(store, seeder):
    seed_quality_variant(seeder, store)
    expect_rows(
        report_result(store, "course_category_capacity_review"),
        "category courses seats duration_hours running ",
        ("product", 3, 23, 36, 2),
    )


def test_enrollment_score_band_review_variant_exact(store, seeder):
    seed_quality_variant(seeder, store)
    expect_rows(
        report_result(store, "enrollment_score_band_review"),
        "band enrollments passed agents ",
        ("50-69", 2, 0, 2),
        ("90+", 2, 2, 2),
        ("below_50", 1, 0, 1),
    )


def test_performance_rating_mix_review_variant_exact(store, seeder):
    seed_quality_variant(seeder, store)
    expect_rows(
        report_result(store, "performance_rating_mix_review"),
        "rating reviews closed agents reviewers ",
        (2, 1, 0, 1, 1),
        (3, 1, 0, 1, 1),
        (4, 1, 0, 1, 1),
        (5, 2, 2, 2, 2),
    )
