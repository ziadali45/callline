"""Scheduling review action tests: exact results and stable refusals."""

from __future__ import annotations

from harness import act, exact, move_record, refuse_action, status_of


def seed_scheduling(store, seeder):
    queue = seeder.seed("queue", name="Support", channel="voice")
    ann = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    bob = seeder.seed("agent", name="Bob", email="bob@example.test", employee_no="E-BOB")
    shift = seeder.seed(
        "shift",
        agent=ann["id"],
        queue=queue["id"],
        starts_at="2026-01-16T08:00:00+00:00",
        ends_at="2026-01-16T16:00:00+00:00",
        planned_break_minutes=30,
    )
    swapped = seeder.seed(
        "shift",
        agent=bob["id"],
        queue=queue["id"],
        starts_at="2026-01-17T08:00:00+00:00",
        ends_at="2026-01-17T16:00:00+00:00",
        planned_break_minutes=30,
    )
    swap = seeder.seed(
        "shift_swap", shift=swapped["id"], requester=bob["id"], cover=ann["id"], reason="family"
    )
    move_record(store, "shift_swap", swap, "approved")
    overtime = seeder.seed(
        "overtime_request",
        agent=ann["id"],
        work_date="2026-01-16",
        hours=2,
        rate_multiplier_pct=50,
        reason="backlog",
    )
    absent_overtime = seeder.seed(
        "overtime_request",
        agent=bob["id"],
        work_date="2026-01-16",
        hours=3,
        rate_multiplier_pct=50,
        reason="cover",
    )
    seeder.seed(
        "absence",
        agent=bob["id"],
        absence_date="2026-01-16",
        kind="sick",
        notified_at="2026-01-16T07:00:00+00:00",
    )
    return shift, swapped, overtime, absent_overtime


def test_approve_overtime_review_guard(store, seeder):
    _shift, _swapped, overtime, absent_overtime = seed_scheduling(store, seeder)
    refuse_action(
        store,
        "overtime_agent_absent",
        "approve_overtime_review_guard",
        overtime_request=absent_overtime["code"],
        reason="backlog needs cover",
    )
    result = act(
        store,
        "approve_overtime_review_guard",
        overtime_request=overtime["code"],
        reason="backlog needs cover",
    )
    exact(result, overtime_request=overtime["code"], status="approved", hours=2)
    refuse_action(
        store,
        "overtime_not_requested",
        "approve_overtime_review_guard",
        overtime_request=overtime["code"],
        reason="backlog needs cover",
    )


def test_cancel_shift_review_guard(store, seeder):
    shift, swapped, _overtime, _absent = seed_scheduling(store, seeder)
    refuse_action(
        store,
        "shift_swap_approved",
        "cancel_shift_review_guard",
        shift=swapped["code"],
        reason="demand dropped sharply",
    )
    refuse_action(
        store,
        "shift_cancel_reason_short",
        "cancel_shift_review_guard",
        shift=shift["code"],
        reason="quiet",
    )
    result = act(
        store,
        "cancel_shift_review_guard",
        shift=shift["code"],
        reason="demand dropped sharply",
    )
    exact(result, shift=shift["code"], status="cancelled", approved_swaps=0)
    assert status_of(store, "shift", shift["code"]) == "cancelled"
