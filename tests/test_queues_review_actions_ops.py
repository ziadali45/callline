"""Queues review action tests: exact results and stable refusals."""

from __future__ import annotations

from harness import act, exact, move_record, refuse_action, status_of


def seed_queues(store, seeder):
    quiet = seeder.seed("queue", name="Quiet", channel="voice")
    busy = seeder.seed("queue", name="Busy", channel="voice")
    for queue in (quiet, busy):
        move_record(store, "queue", queue, "active")
        move_record(store, "queue", queue, "paused")
    agent = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    seeder.seed(
        "shift",
        agent=agent["id"],
        queue=busy["id"],
        starts_at="2026-01-16T08:00:00+00:00",
        ends_at="2026-01-16T16:00:00+00:00",
        planned_break_minutes=30,
    )
    policy = seeder.seed(
        "sla_policy",
        queue=quiet["id"],
        answer_within_seconds=20,
        answer_pct=90,
        resolution_hours=24,
        penalty_per_point=1000,
    )
    move_record(store, "sla_policy", policy, "active")
    return quiet, busy, policy


def test_retire_queue_review_guard_refusals(store, seeder):
    quiet, busy, _policy = seed_queues(store, seeder)
    refuse_action(
        store,
        "queue_shifts_upcoming",
        "retire_queue_review_guard",
        queue=busy["code"],
        reason="queue merged into support",
    )
    refuse_action(
        store,
        "queue_sla_active",
        "retire_queue_review_guard",
        queue=quiet["code"],
        reason="queue merged into support",
    )
    refuse_action(
        store,
        "queue_retire_reason_short",
        "retire_queue_review_guard",
        queue=quiet["code"],
        reason="merge",
    )


def test_supersede_then_retire_queue_review(store, seeder):
    quiet, _busy, policy = seed_queues(store, seeder)
    refuse_action(
        store,
        "sla_no_replacement",
        "supersede_sla_review_guard",
        sla_policy=policy["code"],
        reason="replaced by tighter policy",
    )
    seeder.seed(
        "sla_policy",
        queue=quiet["id"],
        answer_within_seconds=15,
        answer_pct=92,
        resolution_hours=12,
        penalty_per_point=1500,
    )
    result = act(
        store,
        "supersede_sla_review_guard",
        sla_policy=policy["code"],
        reason="replaced by tighter policy",
    )
    exact(result, sla_policy=policy["code"], status="superseded", replacements=1)
    result = act(
        store,
        "retire_queue_review_guard",
        queue=quiet["code"],
        reason="queue merged into support",
    )
    exact(result, queue=quiet["code"], status="retired", upcoming_shifts=0)
    assert status_of(store, "queue", quiet["code"]) == "retired"
    refuse_action(
        store,
        "queue_not_paused",
        "retire_queue_review_guard",
        queue=quiet["code"],
        reason="queue merged into support",
    )
