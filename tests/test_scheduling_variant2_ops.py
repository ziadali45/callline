"""Second variant scenario exact tests for the scheduling group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_scheduling_variant_ops import seed_scheduling_variant


def seed_scheduling_variant2(seeder, store):
    seed_scheduling_variant(seeder, store)

    queue = seeder.seed("queue", name="Night Support", channel="voice")
    move_record(store, "queue", queue, "active")
    fay = seeder.seed("agent", name="Fay", email="fay@example.test", employee_no="E-FAY")
    gil = seeder.seed("agent", name="Gil", email="gil@example.test", employee_no="E-GIL")
    for agent in (fay, gil):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    shifts = []
    for agent, day, break_minutes, statuses in (
        (fay, "19", 60, ()),
        (gil, "20", 60, ()),
        (fay, "18", 45, ("in_progress", "completed")),
        (gil, "17", 45, ("missed",)),
    ):
        shift = seeder.seed(
            "shift",
            agent=agent["id"],
            queue=queue["id"],
            starts_at=f"2026-01-{day}T22:00:00+00:00",
            ends_at=f"2026-01-{int(day) + 1}T06:00:00+00:00",
            planned_break_minutes=break_minutes,
        )
        for status in statuses:
            move_record(store, "shift", shift, status)
        shifts.append(shift)
    swap = seeder.seed(
        "shift_swap",
        shift=shifts[0]["id"],
        requester=fay["id"],
        cover=gil["id"],
        reason="family event",
    )
    for status in ("approved", "completed"):
        move_record(store, "shift_swap", swap, status)
    seeder.seed(
        "shift_swap", shift=shifts[1]["id"], requester=gil["id"], cover=fay["id"], reason="travel"
    )
    for agent, day, kind, statuses in (
        (fay, "2026-01-21", "sick", ("verified", "closed")),
        (gil, "2026-01-22", "other", ()),
    ):
        absence = seeder.seed(
            "absence",
            agent=agent["id"],
            absence_date=day,
            kind=kind,
            notified_at=f"{day}T07:00:00+00:00",
        )
        for status in statuses:
            move_record(store, "absence", absence, status)
    leave = seeder.seed(
        "leave_request",
        agent=fay["id"],
        kind="parental",
        starts_on="2026-05-04",
        ends_on="2026-05-15",
        days=10,
    )
    move_record(store, "leave_request", leave, "approved")
    seeder.seed(
        "leave_request",
        agent=gil["id"],
        kind="unpaid",
        starts_on="2026-06-01",
        ends_on="2026-06-02",
        days=2,
    )
    for agent, day, hours, multiplier, statuses in (
        (fay, "2026-01-19", 4, 100, ("approved", "rejected", "worked")),
        (gil, "2026-01-20", 2, 50, ("approved",)),
    ):
        overtime = seeder.seed(
            "overtime_request",
            agent=agent["id"],
            work_date=day,
            hours=hours,
            rate_multiplier_pct=multiplier,
            reason="night backlog",
        )
        for status in statuses:
            move_record(store, "overtime_request", overtime, status)
    site = seeder.seed("site", name="Night Site", capacity_seats=20)
    move_record(store, "site", site, "active")
    seeder.seed("holiday", name="Summer Day", holiday_date="2026-08-03", site=site["id"], paid=True)
    holiday = seeder.seed(
        "holiday", name="New Year", holiday_date="2026-01-01", site=site["id"], paid=True
    )
    move_record(store, "holiday", holiday, "observed")


def test_shift_queue_load_review_variant2_exact(store, seeder):
    seed_scheduling_variant2(seeder, store)
    expect_rows(
        report_result(store, "shift_queue_load_review"),
        "queue shifts scheduled completed break_minutes agents ",
        ("QUE-0004", 4, 2, 1, 210, 2),
        ("QUE-0003", 3, 2, 1, 120, 2),
        ("QUE-0001", 2, 2, 0, 45, 2),
        ("QUE-0002", 2, 0, 0, 90, 2),
    )


def test_swap_outcome_review_variant2_exact(store, seeder):
    seed_scheduling_variant2(seeder, store)
    expect_rows(
        report_result(store, "swap_outcome_review"),
        "status swaps requesters covers ",
        ("approved", 2, 2, 2),
        ("completed", 1, 1, 1),
        ("requested", 2, 2, 2),
    )


def test_absence_cause_mix_review_variant2_exact(store, seeder):
    seed_scheduling_variant2(seeder, store)
    expect_rows(
        report_result(store, "absence_cause_mix_review"),
        "kind absences verified agents first_date last_date ",
        ("emergency", 1, 1, 1, "2026-01-22", "2026-01-22"),
        ("other", 2, 0, 2, "2025-12-20", "2026-01-22"),
        ("sick", 4, 1, 4, "2026-01-05", "2026-01-21"),
    )


def test_leave_kind_balance_review_variant2_exact(store, seeder):
    seed_scheduling_variant2(seeder, store)
    expect_rows(
        report_result(store, "leave_kind_balance_review"),
        "kind status requests days agents ",
        ("annual", "approved", 2, 10, 2),
        ("annual", "requested", 2, 6, 2),
        ("parental", "approved", 1, 10, 1),
        ("sick", "taken", 1, 2, 1),
        ("unpaid", "requested", 1, 2, 1),
    )


def test_overtime_multiplier_review_variant2_exact(store, seeder):
    seed_scheduling_variant2(seeder, store)
    expect_rows(
        report_result(store, "overtime_multiplier_review"),
        "rate_multiplier_pct requests hours worked agents ",
        (25, 1, 4, 1, 1),
        (50, 3, 7, 1, 3),
        (100, 3, 9, 1, 3),
    )


def test_holiday_site_review_variant2_exact(store, seeder):
    seed_scheduling_variant2(seeder, store)
    expect_rows(
        report_result(store, "holiday_site_review"),
        "site holidays paid_holidays observed first_holiday ",
        ("SIT-0001", 1, 1, 1, "2026-05-01"),
        ("SIT-0002", 2, 2, 1, "2025-12-25"),
        ("SIT-0003", 2, 2, 1, "2026-01-01"),
    )


def test_shift_cover_review_variant2_exact(store, seeder):
    seed_scheduling_variant2(seeder, store)
    expect_rows(
        report_result(store, "shift_cover_review"),
        "queue status shifts agents shift_minutes break_minutes first_start ",
        ("QUE-0001", "scheduled", 2, 2, 720, 45, "2026-01-16T08:00:00+00:00"),
        ("QUE-0002", "cancelled", 1, 1, 480, 30, "2026-01-17T08:00:00+00:00"),
        ("QUE-0002", "missed", 1, 1, 240, 60, "2026-01-10T08:00:00+00:00"),
        ("QUE-0003", "completed", 1, 1, 480, 30, "2026-01-18T14:00:00+00:00"),
        ("QUE-0003", "scheduled", 2, 2, 960, 90, "2026-01-19T14:00:00+00:00"),
        ("QUE-0004", "completed", 1, 1, 480, 45, "2026-01-18T22:00:00+00:00"),
        ("QUE-0004", "missed", 1, 1, 480, 45, "2026-01-17T22:00:00+00:00"),
        ("QUE-0004", "scheduled", 2, 2, 960, 120, "2026-01-19T22:00:00+00:00"),
    )


def test_agent_shift_load_review_variant2_exact(store, seeder):
    seed_scheduling_variant2(seeder, store)
    expect_rows(
        report_result(store, "agent_shift_load_review", as_of="2026-01-15"),
        "agent name upcoming_shifts upcoming_minutes missed_shifts absences ",
        ("AGT-0001", "Ann", 1, 480, 1, 2),
        ("AGT-0003", "Cara", 1, 480, 0, 1),
        ("AGT-0004", "Dan", 1, 480, 0, 1),
        ("AGT-0005", "Fay", 1, 480, 0, 1),
        ("AGT-0006", "Gil", 1, 480, 1, 1),
        ("AGT-0002", "Bob", 1, 240, 0, 1),
    )


def test_swap_fairness_review_variant2_exact(store, seeder):
    seed_scheduling_variant2(seeder, store)
    expect_rows(
        report_result(store, "swap_fairness_review"),
        "requester status swaps covers self_covers ",
        ("AGT-0001", "approved", 1, 1, 0),
        ("AGT-0002", "requested", 1, 1, 0),
        ("AGT-0003", "approved", 1, 1, 0),
        ("AGT-0005", "completed", 1, 1, 0),
        ("AGT-0006", "requested", 1, 1, 0),
    )


def test_absence_kind_review_variant2_exact(store, seeder):
    seed_scheduling_variant2(seeder, store)
    expect_rows(
        report_result(store, "absence_kind_review"),
        "kind status absences agents first_absence last_absence ",
        ("emergency", "verified", 1, 1, "2026-01-22", "2026-01-22"),
        ("other", "reported", 2, 2, "2025-12-20", "2026-01-22"),
        ("sick", "closed", 1, 1, "2026-01-21", "2026-01-21"),
        ("sick", "reported", 2, 2, "2026-01-06", "2026-01-21"),
        ("sick", "verified", 1, 1, "2026-01-05", "2026-01-05"),
    )


def test_leave_liability_review_variant2_exact(store, seeder):
    seed_scheduling_variant2(seeder, store)
    expect_rows(
        report_result(store, "leave_liability_review"),
        "kind status requests days agents earliest_start latest_end ",
        ("annual", "approved", 2, 10, 2, "2026-02-01", "2026-03-06"),
        ("annual", "requested", 2, 6, 2, "2026-03-01", "2026-04-03"),
        ("parental", "approved", 1, 10, 1, "2026-05-04", "2026-05-15"),
        ("sick", "taken", 1, 2, 1, "2026-01-02", "2026-01-03"),
        ("unpaid", "requested", 1, 2, 1, "2026-06-01", "2026-06-02"),
    )


def test_overtime_load_review_variant2_exact(store, seeder):
    seed_scheduling_variant2(seeder, store)
    expect_rows(
        report_result(store, "overtime_load_review"),
        "agent status requests hours highest_multiplier weighted_hours ",
        ("AGT-0001", "approved", 1, 2, 50, 100),
        ("AGT-0001", "requested", 1, 3, 100, 300),
        ("AGT-0002", "worked", 1, 4, 25, 100),
        ("AGT-0003", "requested", 1, 2, 100, 200),
        ("AGT-0004", "worked", 1, 3, 50, 150),
        ("AGT-0005", "worked", 1, 4, 100, 400),
        ("AGT-0006", "approved", 1, 2, 50, 100),
    )


def test_holiday_cover_review_variant2_exact(store, seeder):
    seed_scheduling_variant2(seeder, store)
    expect_rows(
        report_result(store, "holiday_cover_review"),
        "site holidays paid_holidays observed first_holiday last_holiday ",
        ("SIT-0001", 1, 1, 1, "2026-05-01", "2026-05-01"),
        ("SIT-0002", 2, 2, 1, "2025-12-25", "2026-05-01"),
        ("SIT-0003", 2, 2, 1, "2026-01-01", "2026-08-03"),
        ("all-sites", 1, 0, 0, "2026-12-25", "2026-12-25"),
    )


def test_shift_break_ratio_review_variant2_exact(store, seeder):
    seed_scheduling_variant2(seeder, store)
    expect_rows(
        report_result(store, "shift_break_ratio_review"),
        "queue shifts shift_minutes break_minutes break_bp ",
        ("QUE-0002", 1, 240, 60, 2500),
        ("QUE-0004", 4, 1920, 210, 1093),
        ("QUE-0003", 3, 1440, 120, 833),
        ("QUE-0001", 2, 720, 45, 625),
    )
