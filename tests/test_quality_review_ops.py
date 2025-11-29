"""Review depth tests for the quality group: exact cross-entity figures."""

from __future__ import annotations

from harness import (
    assert_desk_registered,
    cli_empty_reports,
    expect_rows,
    move_record,
    report_result,
)

REPORTS = [
    "qa_agent_score_review",
    "qa_evaluator_load_review",
    "qa_criterion_weight_review",
    "coaching_outcome_review",
    "training_course_yield_review",
    "training_agent_progress_review",
    "performance_rating_review",
    "agent_quality_balance_review",
]


def test_quality_review_registered(store):
    assert_desk_registered(REPORTS, [], "quality")


def test_quality_review_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("qa_agent_score_review", ()),
            ("qa_evaluator_load_review", ()),
            ("qa_criterion_weight_review", ()),
            ("coaching_outcome_review", ()),
            ("training_course_yield_review", ()),
            ("training_agent_progress_review", ()),
            ("performance_rating_review", ()),
            ("agent_quality_balance_review", ()),
        ],
    )


def seed_quality_review(seeder, store):

    ann = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    bob = seeder.seed("agent", name="Bob", email="bob@example.test", employee_no="E-BOB")
    qa = seeder.seed("agent", name="Quinn", email="quinn@example.test", employee_no="E-QA")
    for agent in (ann, bob, qa):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    queue = seeder.seed("queue", name="Support", channel="voice")
    disp = seeder.seed("disposition", name="Resolved", category="support")
    call = seeder.seed(
        "call", queue=queue["id"], agent=ann["id"], disposition=disp["id"], talk_seconds=240
    )
    e1 = seeder.seed(
        "qa_evaluation",
        agent=ann["id"],
        evaluator=qa["id"],
        call=call["id"],
        score=90,
        evaluated_at="2026-01-12T10:00:00+00:00",
    )
    e2 = seeder.seed(
        "qa_evaluation",
        agent=ann["id"],
        evaluator=qa["id"],
        call=call["id"],
        score=70,
        evaluated_at="2026-01-13T10:00:00+00:00",
    )
    e3 = seeder.seed(
        "qa_evaluation",
        agent=bob["id"],
        evaluator=qa["id"],
        call=call["id"],
        score=60,
        evaluated_at="2026-01-14T10:00:00+00:00",
    )
    e4 = seeder.seed(
        "qa_evaluation",
        agent=bob["id"],
        evaluator=ann["id"],
        call=call["id"],
        score=80,
        evaluated_at="2026-01-14T11:00:00+00:00",
    )
    for ev in (e1, e2, e3, e4):
        move_record(store, "qa_evaluation", ev, "submitted")
    move_record(store, "qa_evaluation", e1, "calibrated")
    move_record(store, "qa_evaluation", e1, "final")
    move_record(store, "qa_evaluation", e2, "calibrated")
    move_record(store, "qa_evaluation", e3, "calibrated")
    move_record(store, "qa_evaluation", e3, "disputed")
    crit1 = seeder.seed(
        "qa_criterion", name="Greeting", category="opening", weight=10, critical=True
    )
    crit2 = seeder.seed("qa_criterion", name="Accuracy", category="opening", weight=30)
    seeder.seed("qa_criterion", name="Closing", category="closing", weight=20, critical=True)
    move_record(store, "qa_criterion", crit1, "active")
    move_record(store, "qa_criterion", crit2, "active")
    s1 = seeder.seed(
        "coaching_session",
        agent=ann["id"],
        coach=qa["id"],
        topic="empathy",
        scheduled_at="2026-01-10T10:00:00+00:00",
        completed_at="2026-01-10T10:30:00+00:00",
        outcome="improved",
    )
    seeder.seed(
        "coaching_session",
        agent=ann["id"],
        coach=qa["id"],
        topic="pace",
        scheduled_at="2026-01-20T10:00:00+00:00",
    )
    s3 = seeder.seed(
        "coaching_session",
        agent=bob["id"],
        coach=ann["id"],
        topic="accuracy",
        scheduled_at="2026-01-11T10:00:00+00:00",
        completed_at="2026-01-11T10:30:00+00:00",
        outcome="steady",
    )
    move_record(store, "coaching_session", s1, "completed")
    move_record(store, "coaching_session", s3, "completed")
    skill = seeder.seed("skill", name="Billing", category="product")
    course = seeder.seed(
        "training_course",
        name="Billing Basics",
        category="product",
        duration_hours=8,
        capacity=10,
        skill=skill["id"],
    )
    course2 = seeder.seed(
        "training_course",
        name="Advanced Billing",
        category="product",
        duration_hours=16,
        capacity=5,
        skill=skill["id"],
    )
    move_record(store, "training_course", course, "open")
    move_record(store, "training_course", course, "running")
    en1 = seeder.seed(
        "training_enrollment",
        course=course["id"],
        agent=ann["id"],
        enrolled_on="2026-01-05",
        score=95,
    )
    en2 = seeder.seed(
        "training_enrollment",
        course=course["id"],
        agent=bob["id"],
        enrolled_on="2026-01-05",
        score=55,
    )
    en3 = seeder.seed(
        "training_enrollment",
        course=course2["id"],
        agent=ann["id"],
        enrolled_on="2026-01-06",
        score=0,
    )
    for en in (en1, en2, en3):
        move_record(store, "training_enrollment", en, "attending")
    move_record(store, "training_enrollment", en1, "passed")
    move_record(store, "training_enrollment", en2, "passed")
    move_record(store, "training_enrollment", en2, "failed")
    p1 = seeder.seed(
        "performance_review",
        agent=ann["id"],
        reviewer=qa["id"],
        period_start="2025-10-01",
        period_end="2025-12-31",
        rating=5,
    )
    p2 = seeder.seed(
        "performance_review",
        agent=bob["id"],
        reviewer=qa["id"],
        period_start="2025-10-01",
        period_end="2025-12-31",
        rating=2,
    )
    seeder.seed(
        "performance_review",
        agent=ann["id"],
        reviewer=bob["id"],
        period_start="2025-07-01",
        period_end="2025-09-30",
        rating=4,
    )
    move_record(store, "performance_review", p1, "shared")
    move_record(store, "performance_review", p1, "acknowledged")
    move_record(store, "performance_review", p1, "closed")
    move_record(store, "performance_review", p2, "shared")


def test_qa_agent_score_review_exact(store, seeder):
    seed_quality_review(seeder, store)
    expect_rows(
        report_result(store, "qa_agent_score_review"),
        "agent evaluations settled score_total avg_score_x100 lowest_score highest_score disputed ",
        ("AGT-0001", 2, 2, 160, 8000, 70, 90, 0),
        ("AGT-0002", 2, 0, 140, 7000, 60, 80, 1),
    )


def test_qa_evaluator_load_review_exact(store, seeder):
    seed_quality_review(seeder, store)
    expect_rows(
        report_result(store, "qa_evaluator_load_review"),
        "evaluator evaluations agents avg_score_x100 awaiting_calibration disputed ",
        ("AGT-0003", 3, 2, 7333, 0, 1),
        ("AGT-0001", 1, 1, 8000, 1, 0),
    )


def test_qa_criterion_weight_review_exact(store, seeder):
    seed_quality_review(seeder, store)
    expect_rows(
        report_result(store, "qa_criterion_weight_review"),
        "category criteria active_criteria total_weight active_weight critical_criteria heaviest ",
        ("closing", 1, 0, 20, 0, 1, 20),
        ("opening", 2, 2, 40, 40, 1, 30),
    )


def test_coaching_outcome_review_exact(store, seeder):
    seed_quality_review(seeder, store)
    expect_rows(
        report_result(store, "coaching_outcome_review"),
        "coach status sessions agents with_completion_stamp first_scheduled ",
        ("AGT-0001", "completed", 1, 1, 1, "2026-01-11T10:00:00+00:00"),
        ("AGT-0003", "completed", 1, 1, 1, "2026-01-10T10:00:00+00:00"),
        ("AGT-0003", "scheduled", 1, 1, 0, "2026-01-20T10:00:00+00:00"),
    )


def test_training_course_yield_review_exact(store, seeder):
    seed_quality_review(seeder, store)
    expect_rows(
        report_result(store, "training_course_yield_review"),
        "course name status capacity enrolments passed not_passed passed_score_total ",
        ("TRC-0001", "Billing Basics", "running", 10, 2, 1, 1, 95),
        ("TRC-0002", "Advanced Billing", "draft", 5, 1, 0, 0, 0),
    )


def test_training_agent_progress_review_exact(store, seeder):
    seed_quality_review(seeder, store)
    expect_rows(
        report_result(store, "training_agent_progress_review"),
        "agent enrolments passed attending not_passed best_score ",
        ("AGT-0001", 2, 1, 1, 0, 95),
        ("AGT-0002", 1, 0, 0, 1, 55),
    )


def test_performance_rating_review_exact(store, seeder):
    seed_quality_review(seeder, store)
    expect_rows(
        report_result(store, "performance_rating_review"),
        "status reviews agents rating_total avg_rating_x100 strong weak ",
        ("closed", 1, 1, 5, 500, 1, 0),
        ("draft", 1, 1, 4, 400, 1, 0),
        ("shared", 1, 1, 2, 200, 0, 1),
    )


def test_agent_quality_balance_review_exact(store, seeder):
    seed_quality_review(seeder, store)
    expect_rows(
        report_result(store, "agent_quality_balance_review"),
        "agent name settled_evaluations settled_score coaching_completed "
        "coaching_scheduled courses_passed ",
        ("AGT-0001", "Ann", 2, 160, 1, 1, 1),
        ("AGT-0002", "Bob", 0, 0, 1, 0, 0),
        ("AGT-0003", "Quinn", 0, 0, 0, 0, 0),
    )
