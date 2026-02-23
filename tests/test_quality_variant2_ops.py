"""Second variant scenario exact tests for the quality group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_quality_variant_ops import seed_quality_variant


def seed_quality_variant2(seeder, store):
    seed_quality_variant(seeder, store)

    fay = seeder.seed("agent", name="Fay", email="fay@example.test", employee_no="E-FAY")
    ruth = seeder.seed("agent", name="Sara", email="sara@example.test", employee_no="E-SARA")
    for agent in (fay, ruth):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    for name, category, weight, critical in (
        ("Fraud Checks", "risk", 35, True),
        ("Tone", "service", 20, False),
        ("Resolution", "service", 30, False),
    ):
        criterion = seeder.seed(
            "qa_criterion", name=name, category=category, weight=weight, critical=critical
        )
        move_record(store, "qa_criterion", criterion, "active")
    queue = seeder.seed("queue", name="Night Quality", channel="voice")
    disp = seeder.seed("disposition", name="Night Resolved", category="support")
    call = seeder.seed(
        "call", queue=queue["id"], agent=fay["id"], disposition=disp["id"], talk_seconds=480
    )
    for score, statuses in (
        (95, ("submitted", "calibrated", "final")),
        (82, ("submitted", "calibrated")),
        (68, ("submitted", "calibrated", "disputed")),
    ):
        evaluation = seeder.seed(
            "qa_evaluation",
            agent=fay["id"],
            evaluator=ruth["id"],
            call=call["id"],
            score=score,
            evaluated_at="2026-01-14T22:00:00+00:00",
        )
        for status in statuses:
            move_record(store, "qa_evaluation", evaluation, status)
    for topic, statuses in (
        ("fraud", ("completed",)),
        ("tone", ()),
        ("resolution", ("missed",)),
    ):
        session = seeder.seed(
            "coaching_session",
            agent=fay["id"],
            coach=ruth["id"],
            topic=topic,
            scheduled_at="2026-01-20T22:00:00+00:00",
        )
        for status in statuses:
            move_record(store, "coaching_session", session, status)
    skill = seeder.seed("skill", name="Fraud", category="risk", certification_required=True)
    move_record(store, "skill", skill, "active")
    course = seeder.seed(
        "training_course",
        name="Fraud Prevention",
        category="risk",
        duration_hours=16,
        capacity=6,
        skill=skill["id"],
    )
    for status in ("open", "running"):
        move_record(store, "training_course", course, status)
    for agent, score, statuses in (
        (fay, 96, ("attending", "passed")),
        (ruth, 71, ("attending",)),
    ):
        enrollment = seeder.seed(
            "training_enrollment",
            course=course["id"],
            agent=agent["id"],
            enrolled_on="2026-01-07",
            score=score,
        )
        for status in statuses:
            move_record(store, "training_enrollment", enrollment, status)
    for agent, reviewer, rating, statuses in (
        (fay, ruth, 5, ("shared", "acknowledged", "closed")),
        (ruth, fay, 4, ("shared",)),
    ):
        review = seeder.seed(
            "performance_review",
            agent=agent["id"],
            reviewer=reviewer["id"],
            period_start="2025-10-01",
            period_end="2025-12-31",
            rating=rating,
        )
        for status in statuses:
            move_record(store, "performance_review", review, status)


def test_qa_criterion_category_review_variant2_exact(store, seeder):
    seed_quality_variant2(seeder, store)
    expect_rows(
        report_result(store, "qa_criterion_category_review"),
        "category criteria active total_weight critical_criteria largest_weight ",
        ("closing", 1, 0, 20, 1, 20),
        ("opening", 2, 2, 40, 1, 30),
        ("risk", 2, 2, 75, 2, 40),
        ("service", 3, 3, 75, 0, 30),
    )


def test_qa_evaluator_volume_review_variant2_exact(store, seeder):
    seed_quality_variant2(seeder, store)
    expect_rows(
        report_result(store, "qa_evaluator_volume_review"),
        "evaluator evaluations score_total avg_score finalised ",
        ("AGT-0003", 3, 220, 73, 1),
        ("AGT-0007", 3, 245, 81, 1),
        ("AGT-0005", 2, 162, 81, 1),
        ("AGT-0001", 1, 80, 80, 0),
    )


def test_coaching_topic_review_variant2_exact(store, seeder):
    seed_quality_variant2(seeder, store)
    expect_rows(
        report_result(store, "coaching_topic_review"),
        "topic sessions completed scheduled agents coaches ",
        ("accuracy", 1, 1, 0, 1, 1),
        ("compliance", 1, 0, 1, 1, 1),
        ("empathy", 2, 2, 0, 2, 2),
        ("fraud", 1, 1, 0, 1, 1),
        ("pace", 1, 0, 1, 1, 1),
        ("resolution", 1, 0, 0, 1, 1),
        ("tone", 1, 0, 1, 1, 1),
    )


def test_course_category_capacity_review_variant2_exact(store, seeder):
    seed_quality_variant2(seeder, store)
    expect_rows(
        report_result(store, "course_category_capacity_review"),
        "category courses seats duration_hours running ",
        ("product", 3, 23, 36, 2),
        ("risk", 1, 6, 16, 1),
    )


def test_enrollment_score_band_review_variant2_exact(store, seeder):
    seed_quality_variant2(seeder, store)
    expect_rows(
        report_result(store, "enrollment_score_band_review"),
        "band enrollments passed agents ",
        ("50-69", 2, 0, 2),
        ("70-89", 1, 0, 1),
        ("90+", 3, 3, 3),
        ("below_50", 1, 0, 1),
    )


def test_performance_rating_mix_review_variant2_exact(store, seeder):
    seed_quality_variant2(seeder, store)
    expect_rows(
        report_result(store, "performance_rating_mix_review"),
        "rating reviews closed agents reviewers ",
        (2, 1, 0, 1, 1),
        (3, 1, 0, 1, 1),
        (4, 2, 0, 2, 2),
        (5, 3, 3, 3, 3),
    )


def test_qa_agent_score_review_variant2_exact(store, seeder):
    seed_quality_variant2(seeder, store)
    expect_rows(
        report_result(store, "qa_agent_score_review"),
        "agent evaluations settled score_total avg_score_x100 lowest_score highest_score disputed ",
        ("AGT-0006", 3, 2, 245, 8166, 68, 95, 1),
        ("AGT-0004", 2, 2, 162, 8100, 74, 88, 0),
        ("AGT-0001", 2, 2, 160, 8000, 70, 90, 0),
        ("AGT-0002", 2, 0, 140, 7000, 60, 80, 1),
    )


def test_qa_evaluator_load_review_variant2_exact(store, seeder):
    seed_quality_variant2(seeder, store)
    expect_rows(
        report_result(store, "qa_evaluator_load_review"),
        "evaluator evaluations agents avg_score_x100 awaiting_calibration disputed ",
        ("AGT-0003", 3, 2, 7333, 0, 1),
        ("AGT-0007", 3, 1, 8166, 0, 1),
        ("AGT-0005", 2, 1, 8100, 0, 0),
        ("AGT-0001", 1, 1, 8000, 1, 0),
    )


def test_qa_criterion_weight_review_variant2_exact(store, seeder):
    seed_quality_variant2(seeder, store)
    expect_rows(
        report_result(store, "qa_criterion_weight_review"),
        "category criteria active_criteria total_weight active_weight critical_criteria heaviest ",
        ("closing", 1, 0, 20, 0, 1, 20),
        ("opening", 2, 2, 40, 40, 1, 30),
        ("risk", 2, 2, 75, 75, 2, 40),
        ("service", 3, 3, 75, 75, 0, 30),
    )


def test_coaching_outcome_review_variant2_exact(store, seeder):
    seed_quality_variant2(seeder, store)
    expect_rows(
        report_result(store, "coaching_outcome_review"),
        "coach status sessions agents with_completion_stamp first_scheduled ",
        ("AGT-0001", "completed", 1, 1, 1, "2026-01-11T10:00:00+00:00"),
        ("AGT-0003", "completed", 1, 1, 1, "2026-01-10T10:00:00+00:00"),
        ("AGT-0003", "scheduled", 1, 1, 0, "2026-01-20T10:00:00+00:00"),
        ("AGT-0005", "completed", 1, 1, 1, "2026-01-12T10:00:00+00:00"),
        ("AGT-0005", "scheduled", 1, 1, 0, "2026-01-22T10:00:00+00:00"),
        ("AGT-0007", "completed", 1, 1, 0, "2026-01-20T22:00:00+00:00"),
        ("AGT-0007", "missed", 1, 1, 0, "2026-01-20T22:00:00+00:00"),
        ("AGT-0007", "scheduled", 1, 1, 0, "2026-01-20T22:00:00+00:00"),
    )


def test_training_course_yield_review_variant2_exact(store, seeder):
    seed_quality_variant2(seeder, store)
    expect_rows(
        report_result(store, "training_course_yield_review"),
        "course name status capacity enrolments passed not_passed passed_score_total ",
        ("TRC-0001", "Billing Basics", "running", 10, 2, 1, 1, 95),
        ("TRC-0002", "Advanced Billing", "draft", 5, 1, 0, 0, 0),
        ("TRC-0003", "Payment Handling", "running", 8, 2, 1, 0, 93),
        ("TRC-0004", "Fraud Prevention", "running", 6, 2, 1, 0, 96),
    )


def test_training_agent_progress_review_variant2_exact(store, seeder):
    seed_quality_variant2(seeder, store)
    expect_rows(
        report_result(store, "training_agent_progress_review"),
        "agent enrolments passed attending not_passed best_score ",
        ("AGT-0001", 2, 1, 1, 0, 95),
        ("AGT-0002", 1, 0, 0, 1, 55),
        ("AGT-0004", 1, 1, 0, 0, 93),
        ("AGT-0005", 1, 0, 0, 0, 58),
        ("AGT-0006", 1, 1, 0, 0, 96),
        ("AGT-0007", 1, 0, 1, 0, 71),
    )


def test_performance_rating_review_variant2_exact(store, seeder):
    seed_quality_variant2(seeder, store)
    expect_rows(
        report_result(store, "performance_rating_review"),
        "status reviews agents rating_total avg_rating_x100 strong weak ",
        ("closed", 3, 3, 15, 500, 3, 0),
        ("draft", 2, 2, 7, 350, 1, 0),
        ("shared", 2, 2, 6, 300, 1, 1),
    )


def test_agent_quality_balance_review_variant2_exact(store, seeder):
    seed_quality_variant2(seeder, store)
    expect_rows(
        report_result(store, "agent_quality_balance_review"),
        "agent name settled_evaluations settled_score coaching_completed "
        "coaching_scheduled courses_passed ",
        ("AGT-0001", "Ann", 2, 160, 1, 1, 1),
        ("AGT-0002", "Bob", 0, 0, 1, 0, 0),
        ("AGT-0003", "Quinn", 0, 0, 0, 0, 0),
        ("AGT-0004", "Maya", 2, 162, 1, 1, 1),
        ("AGT-0005", "Ruth", 0, 0, 0, 0, 0),
        ("AGT-0006", "Fay", 2, 177, 1, 1, 1),
        ("AGT-0007", "Sara", 0, 0, 0, 0, 0),
    )
