"""Interactions review action tests: exact results and refusals."""

from __future__ import annotations

from harness import act, exact, move_record, refuse_action, status_of


def seed_interactions(store, seeder):
    queue = seeder.seed("queue", name="Support", channel="voice")
    agent = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    clean = seeder.seed(
        "ticket", queue=queue["id"], agent=agent["id"], subject="Billing", priority="high"
    )
    blocked = seeder.seed(
        "ticket", queue=queue["id"], agent=agent["id"], subject="Outage", priority="urgent"
    )
    for ticket in (clean, blocked):
        move_record(store, "ticket", ticket, "assigned")
        move_record(store, "ticket", ticket, "in_progress")
        move_record(store, "ticket", ticket, "waiting")
        move_record(store, "ticket", ticket, "resolved")
    seeder.seed(
        "escalation",
        ticket=blocked["id"],
        level=2,
        raised_by=agent["id"],
    )
    callback = seeder.seed(
        "callback",
        queue=queue["id"],
        agent=agent["id"],
        due_at="2026-01-15T10:00:00+00:00",
        attempts=1,
    )
    exhausted = seeder.seed(
        "callback",
        queue=queue["id"],
        agent=agent["id"],
        due_at="2026-01-15T11:00:00+00:00",
        attempts=3,
    )
    for entry in (callback, exhausted):
        move_record(store, "callback", entry, "due")
    return clean, blocked, callback, exhausted


def test_close_ticket_review_guard(store, seeder):
    clean, blocked, _callback, _exhausted = seed_interactions(store, seeder)
    refuse_action(
        store,
        "ticket_escalation_open",
        "close_ticket_review_guard",
        ticket=blocked["code"],
        reason="resolution confirmed by customer",
    )
    result = act(
        store,
        "close_ticket_review_guard",
        ticket=clean["code"],
        reason="resolution confirmed by customer",
    )
    exact(result, ticket=clean["code"], status="closed", open_escalations=0)
    assert status_of(store, "ticket", clean["code"]) == "closed"
    refuse_action(
        store,
        "ticket_not_resolved",
        "close_ticket_review_guard",
        ticket=clean["code"],
        reason="resolution confirmed by customer",
    )


def test_complete_callback_review_guard(store, seeder):
    _clean, _blocked, callback, exhausted = seed_interactions(store, seeder)
    refuse_action(
        store,
        "callback_attempts_exhausted",
        "complete_callback_review_guard",
        callback=exhausted["code"],
        max_attempts=3,
        reason="customer reached and helped",
    )
    refuse_action(
        store,
        "callback_reason_short",
        "complete_callback_review_guard",
        callback=callback["code"],
        max_attempts=3,
        reason="done",
    )
    result = act(
        store,
        "complete_callback_review_guard",
        callback=callback["code"],
        max_attempts=3,
        reason="customer reached and helped",
    )
    exact(result, callback=callback["code"], status="completed", attempts=1, max_attempts=3)
