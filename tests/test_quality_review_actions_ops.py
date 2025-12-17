"""Quality review action tests: exact results and stable refusals."""

from __future__ import annotations

from harness import act, exact, move_record, refuse_action, status_of


def seed_quality(store, seeder):
    queue = seeder.seed("queue", name="Support", channel="voice")
    agent = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    qa = seeder.seed("agent", name="Quinn", email="quinn@example.test", employee_no="E-QA")
    disposition = seeder.seed("disposition", name="Resolved", category="support")
    call = seeder.seed(
        "call",
        queue=queue["id"],
        agent=agent["id"],
        disposition=disposition["id"],
        talk_seconds=240,
    )
    strong = seeder.seed(
        "qa_evaluation",
        agent=agent["id"],
        evaluator=qa["id"],
        call=call["id"],
        score=92,
        evaluated_at="2026-01-11T10:00:00+00:00",
    )
    weak = seeder.seed(
        "qa_evaluation",
        agent=agent["id"],
        evaluator=qa["id"],
        call=call["id"],
        score=64,
        evaluated_at="2026-01-11T11:00:00+00:00",
    )
    for evaluation in (strong, weak):
        move_record(store, "qa_evaluation", evaluation, "submitted")
        move_record(store, "qa_evaluation", evaluation, "calibrated")
    skill = seeder.seed("skill", name="Billing", category="product")
    course = seeder.seed(
        "training_course",
        name="De-escalation",
        category="product",
        duration_hours=8,
        capacity=4,
        skill=skill["id"],
    )
    enrollment = seeder.seed(
        "training_enrollment",
        course=course["id"],
        agent=agent["id"],
        enrolled_on="2026-01-05",
        score=95,
    )
    move_record(store, "training_course", course, "open")
    move_record(store, "training_course", course, "running")
    move_record(store, "training_enrollment", enrollment, "attending")
    return strong, weak, course, enrollment


def test_finalise_qa_review_guard(store, seeder):
    strong, weak, _course, _enrollment = seed_quality(store, seeder)
    refuse_action(
        store,
        "qa_below_pass_mark",
        "finalise_qa_review_guard",
        qa_evaluation=weak["code"],
        pass_mark_pct=80,
        reason="calibration session agreed",
    )
    result = act(
        store,
        "finalise_qa_review_guard",
        qa_evaluation=strong["code"],
        pass_mark_pct=80,
        reason="calibration session agreed",
    )
    exact(result, qa_evaluation=strong["code"], status="final", score=92)
    assert status_of(store, "qa_evaluation", strong["code"]) == "final"


def test_archive_course_review_guard(store, seeder):
    _strong, _weak, course, enrollment = seed_quality(store, seeder)
    move_record(store, "training_course", course, "completed")
    refuse_action(
        store,
        "course_attending_open",
        "archive_course_review_guard",
        training_course=course["code"],
        reason="cohort finished and recorded",
    )
    move_record(store, "training_enrollment", enrollment, "passed")
    result = act(
        store,
        "archive_course_review_guard",
        training_course=course["code"],
        reason="cohort finished and recorded",
    )
    exact(result, training_course=course["code"], status="archived", passed_enrollments=1)
