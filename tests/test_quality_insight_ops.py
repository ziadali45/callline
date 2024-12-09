"""Exact-figure scenarios for quality insight reports and actions."""

import callline.actions_quality_insight
import callline.reports_quality_insight  # noqa: F401  (registers both)
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    exact,
    named_agent,
    refusals,
    report_result,
    row_tuples,
    status_of,
    walk_record,
)

AS_OF = "2026-02-15"
REPORT_NAMES = [
    "qa_criterion_category_weight",
    "qa_evaluator_month_load",
    "coaching_topic_outcomes",
    "training_course_category_fill",
    "training_enrollment_score_bands",
    "performance_review_period_ratings",
    "agent_quality_depth",
    "qa_score_status_mix",
]
ACTION_NAMES = [
    "activate_qa_criterion_guard",
    "cancel_coaching_guard",
    "complete_training_course_guard",
    "share_performance_review_guard",
]


def scenario(store, seeder):
    maya = named_agent(seeder, "Maya")
    omar = named_agent(seeder, "Omar")
    criteria = []
    for name, category, weight, critical, status in [
        ("Greeting", "opening", 30, False, "active"),
        ("Compliance", "opening", 50, True, "draft"),
        ("Close", "closing", 20, False, "active"),
    ]:
        criterion = seeder.seed(
            "qa_criterion",
            name=name,
            category=category,
            weight=weight,
            critical=critical,
        )
        if status == "active":
            walk_record(store, "qa_criterion", criterion, "active")
        criteria.append(criterion)
    for score, evaluated, status in [
        (90, "2026-02-01T10:00:00+00:00", "final"),
        (70, "2026-02-02T10:00:00+00:00", "calibrated"),
        (50, "2026-01-15T10:00:00+00:00", "disputed"),
    ]:
        evaluation = seeder.seed(
            "qa_evaluation",
            agent=maya["id"],
            evaluator=omar["id"],
            score=score,
            evaluated_at=evaluated,
        )
        if status == "calibrated":
            walk_record(store, "qa_evaluation", evaluation, "submitted", "calibrated")
        elif status == "final":
            walk_record(store, "qa_evaluation", evaluation, "submitted", "calibrated", "final")
        elif status == "disputed":
            walk_record(store, "qa_evaluation", evaluation, "submitted", "disputed")
    sessions = []
    for topic, scheduled, status in [
        ("empathy", "2026-02-20T10:00:00+00:00", "scheduled"),
        ("empathy", "2026-02-01T10:00:00+00:00", "completed"),
        ("sales", "2026-02-02T10:00:00+00:00", "missed"),
    ]:
        session = seeder.seed(
            "coaching_session",
            agent=maya["id"],
            coach=omar["id"],
            topic=topic,
            scheduled_at=scheduled,
        )
        if status != "scheduled":
            walk_record(store, "coaching_session", session, status)
        sessions.append(session)
    course = seeder.seed(
        "training_course",
        name="Billing Basics",
        category="finance",
        duration_hours=8,
        capacity=10,
    )
    walk_record(store, "training_course", course, "open", "running")
    for agent, score, status in [(maya, 90, "passed"), (omar, 40, "failed")]:
        enrollment = seeder.seed(
            "training_enrollment",
            course=course["id"],
            agent=agent["id"],
            enrolled_on="2026-01-01",
            score=score,
        )
        walk_record(store, "training_enrollment", enrollment, "attending", "passed")
        if status == "failed":
            walk_record(store, "training_enrollment", enrollment, "failed")
    reviews = []
    for rating, status in [(5, "closed"), (3, "draft")]:
        review = seeder.seed(
            "performance_review",
            agent=maya["id"],
            reviewer=omar["id"],
            period_start="2026-01-01",
            period_end="2026-01-31",
            rating=rating,
        )
        if status == "closed":
            walk_record(store, "performance_review", review, "shared", "acknowledged", "closed")
        reviews.append(review)
    return {
        "maya": maya,
        "omar": omar,
        "criteria": criteria,
        "sessions": sessions,
        "course": course,
        "reviews": reviews,
    }


def test_quality_insight_registration_and_empty_quiet(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "quality")
    assert len(REPORT_NAMES) == 8 and len(ACTION_NAMES) == 4
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF)


def test_quality_insight_reports_exact(store, seeder):
    scenario(store, seeder)
    weight = report_result(store, "qa_criterion_category_weight")
    keys = (
        "category criteria active_criteria draft_criteria retired_criteria "
        "total_weight critical_criteria critical_weight critical_weight_bp"
    )
    assert row_tuples(weight, keys) == [
        ("closing", 1, 1, 0, 0, 20, 0, 0, 0),
        ("opening", 2, 1, 1, 0, 80, 1, 50, 6250),
    ]
    load = report_result(store, "qa_evaluator_month_load")
    keys = (
        "evaluator evaluated_month evaluations agents avg_score_x100 min_score "
        "max_score final_evaluations disputed with_call"
    )
    assert row_tuples(load, keys) == [
        ("Omar", "2026-01", 1, 1, 5000, 50, 50, 0, 1, 0),
        ("Omar", "2026-02", 2, 1, 8000, 70, 90, 1, 0, 0),
    ]
    topics = report_result(store, "coaching_topic_outcomes")
    keys = "topic sessions completed scheduled missed cancelled agents coaches completion_bp"
    assert row_tuples(topics, keys) == [
        ("empathy", 2, 1, 1, 0, 0, 1, 1, 10000),
        ("sales", 1, 0, 0, 1, 0, 1, 1, 0),
    ]
    fill = report_result(store, "training_course_category_fill")
    keys = "category courses live_courses capacity enrollments active_enrollments passed failed"
    assert row_tuples(fill, keys) == [("finance", 1, 1, 10, 2, 0, 1, 1)]
    bands = report_result(store, "training_enrollment_score_bands")
    keys = "score_band enrollments passed failed dropped courses agents"
    assert row_tuples(bands, keys) == [
        ("below_50", 1, 0, 1, 0, 1, 1),
        ("85_plus", 1, 1, 0, 0, 1, 1),
    ]
    ratings = report_result(store, "performance_review_period_ratings")
    keys = (
        "period_month reviews agents reviewers avg_rating_x100 min_rating max_rating closed draft"
    )
    assert row_tuples(ratings, keys) == [("2026-01", 2, 1, 1, 400, 3, 5, 1, 1)]
    depth = report_result(store, "agent_quality_depth")
    keys = (
        "agent agent_status scored_evaluations avg_qa_score_x100 "
        "completed_coaching passed_training closed_reviews"
    )
    assert row_tuples(depth, keys) == [
        ("Maya", "applicant", 2, 8000, 1, 1, 1),
        ("Omar", "applicant", 0, 0, 0, 0, 0),
    ]
    mix = report_result(store, "qa_score_status_mix")
    keys = "status score_band evaluations agents evaluators avg_score_x100"
    assert row_tuples(mix, keys) == [
        ("calibrated", "60_79", 1, 1, 1, 7000),
        ("disputed", "below_60", 1, 1, 1, 5000),
        ("final", "80_plus", 1, 1, 1, 9000),
    ]


def test_quality_insight_actions_exact_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    criterion = seeded["criteria"][1]
    result = act(
        store,
        "activate_qa_criterion_guard",
        criterion=criterion["code"],
        reason="rubric approved",
    )
    exact(
        result,
        criterion=criterion["code"],
        name="Compliance",
        category="opening",
        weight=50,
        status="active",
        category_active_weight=80,
    )
    refusals(
        store,
        "activate_qa_criterion_guard",
        ("criterion_not_draft", {"criterion": criterion["code"], "reason": "rubric approved"}),
    )
    session = seeded["sessions"][0]
    result = act(
        store,
        "cancel_coaching_guard",
        session=session["code"],
        as_of=AS_OF,
        reason="agent unavailable",
    )
    exact(
        result,
        session=session["code"],
        topic="empathy",
        status="cancelled",
        agent=seeded["maya"]["code"],
        coach=seeded["omar"]["code"],
    )
    refusals(
        store,
        "cancel_coaching_guard",
        (
            "coaching_not_scheduled",
            {"session": session["code"], "as_of": AS_OF, "reason": "agent unavailable"},
        ),
    )
    course = seeded["course"]
    result = act(
        store, "complete_training_course_guard", course=course["code"], reason="cohort finished"
    )
    exact(
        result,
        course=course["code"],
        name="Billing Basics",
        category="finance",
        status="completed",
        passed=1,
    )
    refusals(
        store,
        "complete_training_course_guard",
        ("course_not_running", {"course": course["code"], "reason": "cohort finished"}),
    )
    review = seeded["reviews"][1]
    result = act(
        store,
        "share_performance_review_guard",
        review=review["code"],
        as_of=AS_OF,
        reason="period complete",
    )
    exact(
        result,
        review=review["code"],
        rating=3,
        status="shared",
        agent=seeded["maya"]["code"],
        reviewer=seeded["omar"]["code"],
    )
    refusals(
        store,
        "share_performance_review_guard",
        (
            "review_not_draft",
            {"review": review["code"], "as_of": AS_OF, "reason": "period complete"},
        ),
    )
    assert status_of(store, "performance_review", review["code"]) == "shared"
