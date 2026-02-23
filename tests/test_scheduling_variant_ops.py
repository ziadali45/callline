"""Variant scenario exact tests for the scheduling group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_scheduling_review_ops import seed_scheduling_review


def seed_scheduling_variant(seeder, store):
    seed_scheduling_review(seeder, store)

    queue = seeder.seed("queue", name="Evening Support", channel="voice")
    move_record(store, "queue", queue, "active")
    cara = seeder.seed("agent", name="Cara", email="cara@example.test", employee_no="E-CARA")
    dan = seeder.seed("agent", name="Dan", email="dan@example.test", employee_no="E-DAN")
    for agent in (cara, dan):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    shift = seeder.seed(
        "shift",
        agent=cara["id"],
        queue=queue["id"],
        starts_at="2026-01-19T14:00:00+00:00",
        ends_at="2026-01-19T22:00:00+00:00",
        planned_break_minutes=45,
    )
    seeder.seed(
        "shift",
        agent=dan["id"],
        queue=queue["id"],
        starts_at="2026-01-20T14:00:00+00:00",
        ends_at="2026-01-20T22:00:00+00:00",
        planned_break_minutes=45,
    )
    shift3 = seeder.seed(
        "shift",
        agent=cara["id"],
        queue=queue["id"],
        starts_at="2026-01-18T14:00:00+00:00",
        ends_at="2026-01-18T22:00:00+00:00",
        planned_break_minutes=30,
    )
    move_record(store, "shift", shift3, "in_progress")
    move_record(store, "shift", shift3, "completed")
    swap = seeder.seed(
        "shift_swap",
        shift=shift["id"],
        requester=cara["id"],
        cover=dan["id"],
        reason="family event",
    )
    move_record(store, "shift_swap", swap, "approved")
    seeder.seed(
        "absence",
        agent=dan["id"],
        absence_date="2026-01-21",
        kind="sick",
        notified_at="2026-01-21T07:00:00+00:00",
    )
    absence = seeder.seed(
        "absence",
        agent=cara["id"],
        absence_date="2026-01-22",
        kind="emergency",
        notified_at="2026-01-20T09:00:00+00:00",
    )
    move_record(store, "absence", absence, "verified")
    leave = seeder.seed(
        "leave_request",
        agent=cara["id"],
        kind="annual",
        starts_on="2026-03-02",
        ends_on="2026-03-06",
        days=5,
    )
    move_record(store, "leave_request", leave, "approved")
    seeder.seed(
        "leave_request",
        agent=dan["id"],
        kind="annual",
        starts_on="2026-04-01",
        ends_on="2026-04-03",
        days=3,
    )
    overtime = seeder.seed(
        "overtime_request",
        agent=dan["id"],
        work_date="2026-01-19",
        hours=3,
        rate_multiplier_pct=50,
        reason="evening backlog",
    )
    move_record(store, "overtime_request", overtime, "approved")
    move_record(store, "overtime_request", overtime, "rejected")
    move_record(store, "overtime_request", overtime, "worked")
    seeder.seed(
        "overtime_request",
        agent=cara["id"],
        work_date="2026-01-20",
        hours=2,
        rate_multiplier_pct=100,
        reason="weekend cover",
    )
    site = seeder.seed("site", name="Evening Site", capacity_seats=25)
    move_record(store, "site", site, "active")
    seeder.seed("holiday", name="Spring Day", holiday_date="2026-05-01", site=site["id"], paid=True)
    holiday = seeder.seed(
        "holiday", name="Winter Day", holiday_date="2025-12-25", site=site["id"], paid=True
    )
    move_record(store, "holiday", holiday, "observed")


def test_shift_queue_load_review_variant_exact(store, seeder):
    seed_scheduling_variant(seeder, store)
    expect_rows(
        report_result(store, "shift_queue_load_review"),
        "queue shifts scheduled completed break_minutes agents ",
        ("QUE-0003", 3, 2, 1, 120, 2),
        ("QUE-0001", 2, 2, 0, 45, 2),
        ("QUE-0002", 2, 0, 0, 90, 2),
    )


def test_swap_outcome_review_variant_exact(store, seeder):
    seed_scheduling_variant(seeder, store)
    expect_rows(
        report_result(store, "swap_outcome_review"),
        "status swaps requesters covers ",
        ("approved", 2, 2, 2),
        ("requested", 1, 1, 1),
    )


def test_absence_cause_mix_review_variant_exact(store, seeder):
    seed_scheduling_variant(seeder, store)
    expect_rows(
        report_result(store, "absence_cause_mix_review"),
        "kind absences verified agents first_date last_date ",
        ("emergency", 1, 1, 1, "2026-01-22", "2026-01-22"),
        ("other", 1, 0, 1, "2025-12-20", "2025-12-20"),
        ("sick", 3, 1, 3, "2026-01-05", "2026-01-21"),
    )


def test_leave_kind_balance_review_variant_exact(store, seeder):
    seed_scheduling_variant(seeder, store)
    expect_rows(
        report_result(store, "leave_kind_balance_review"),
        "kind status requests days agents ",
        ("annual", "approved", 2, 10, 2),
        ("annual", "requested", 2, 6, 2),
        ("sick", "taken", 1, 2, 1),
    )


def test_overtime_multiplier_review_variant_exact(store, seeder):
    seed_scheduling_variant(seeder, store)
    expect_rows(
        report_result(store, "overtime_multiplier_review"),
        "rate_multiplier_pct requests hours worked agents ",
        (25, 1, 4, 1, 1),
        (50, 2, 5, 1, 2),
        (100, 2, 5, 0, 2),
    )


def test_holiday_site_review_variant_exact(store, seeder):
    seed_scheduling_variant(seeder, store)
    expect_rows(
        report_result(store, "holiday_site_review"),
        "site holidays paid_holidays observed first_holiday ",
        ("SIT-0001", 1, 1, 1, "2026-05-01"),
        ("SIT-0002", 2, 2, 1, "2025-12-25"),
    )
