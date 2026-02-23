"""Review depth tests for the scheduling group: exact cross-entity figures."""

from __future__ import annotations

from harness import (
    assert_desk_registered,
    cli_empty_reports,
    expect_rows,
    move_record,
    report_result,
)

REPORTS = [
    "shift_cover_review",
    "agent_shift_load_review",
    "swap_fairness_review",
    "absence_kind_review",
    "leave_liability_review",
    "overtime_load_review",
    "holiday_cover_review",
    "shift_break_ratio_review",
]


def test_scheduling_review_registered(store):
    assert_desk_registered(REPORTS, [], "scheduling")


def test_scheduling_review_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("shift_cover_review", ()),
            ("agent_shift_load_review", ("--as-of", "2026-01-15")),
            ("swap_fairness_review", ()),
            ("absence_kind_review", ()),
            ("leave_liability_review", ()),
            ("overtime_load_review", ()),
            ("holiday_cover_review", ()),
            ("shift_break_ratio_review", ()),
        ],
    )


def seed_scheduling_review(seeder, store):

    queue = seeder.seed("queue", name="Support", channel="voice")
    desk = seeder.seed("queue", name="Desk", channel="chat")
    ann = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    bob = seeder.seed("agent", name="Bob", email="bob@example.test", employee_no="E-BOB")
    for agent in (ann, bob):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    s1 = seeder.seed(
        "shift",
        agent=ann["id"],
        queue=queue["id"],
        starts_at="2026-01-16T08:00:00+00:00",
        ends_at="2026-01-16T16:00:00+00:00",
        planned_break_minutes=30,
    )
    s2 = seeder.seed(
        "shift",
        agent=bob["id"],
        queue=queue["id"],
        starts_at="2026-01-16T09:00:00+00:00",
        ends_at="2026-01-16T13:00:00+00:00",
        planned_break_minutes=15,
    )
    s3 = seeder.seed(
        "shift",
        agent=ann["id"],
        queue=desk["id"],
        starts_at="2026-01-10T08:00:00+00:00",
        ends_at="2026-01-10T12:00:00+00:00",
        planned_break_minutes=60,
    )
    s4 = seeder.seed(
        "shift",
        agent=bob["id"],
        queue=desk["id"],
        starts_at="2026-01-17T08:00:00+00:00",
        ends_at="2026-01-17T16:00:00+00:00",
        planned_break_minutes=30,
    )
    move_record(store, "shift", s3, "missed")
    move_record(store, "shift", s4, "cancelled")
    w1 = seeder.seed(
        "shift_swap", shift=s1["id"], requester=ann["id"], cover=bob["id"], reason="appointment"
    )
    seeder.seed(
        "shift_swap", shift=s2["id"], requester=bob["id"], cover=ann["id"], reason="family matter"
    )
    move_record(store, "shift_swap", w1, "approved")
    a1 = seeder.seed(
        "absence",
        agent=ann["id"],
        absence_date="2026-01-05",
        kind="sick",
        notified_at="2026-01-05T07:00:00+00:00",
    )
    seeder.seed(
        "absence",
        agent=bob["id"],
        absence_date="2026-01-06",
        kind="sick",
        notified_at="2026-01-06T07:30:00+00:00",
    )
    seeder.seed(
        "absence",
        agent=ann["id"],
        absence_date="2025-12-20",
        kind="other",
        notified_at="2025-12-19T18:00:00+00:00",
    )
    move_record(store, "absence", a1, "verified")
    l1 = seeder.seed(
        "leave_request",
        agent=ann["id"],
        kind="annual",
        starts_on="2026-02-01",
        ends_on="2026-02-05",
        days=5,
    )
    seeder.seed(
        "leave_request",
        agent=bob["id"],
        kind="annual",
        starts_on="2026-03-01",
        ends_on="2026-03-03",
        days=3,
    )
    l3 = seeder.seed(
        "leave_request",
        agent=ann["id"],
        kind="sick",
        starts_on="2026-01-02",
        ends_on="2026-01-03",
        days=2,
    )
    move_record(store, "leave_request", l1, "approved")
    move_record(store, "leave_request", l3, "approved")
    move_record(store, "leave_request", l3, "rejected")
    move_record(store, "leave_request", l3, "taken")
    o1 = seeder.seed(
        "overtime_request",
        agent=ann["id"],
        work_date="2026-01-16",
        hours=2,
        rate_multiplier_pct=50,
        reason="backlog",
    )
    seeder.seed(
        "overtime_request",
        agent=ann["id"],
        work_date="2026-01-17",
        hours=3,
        rate_multiplier_pct=100,
        reason="launch",
    )
    o3 = seeder.seed(
        "overtime_request",
        agent=bob["id"],
        work_date="2026-01-16",
        hours=4,
        rate_multiplier_pct=25,
        reason="cover",
    )
    move_record(store, "overtime_request", o1, "approved")
    move_record(store, "overtime_request", o3, "approved")
    move_record(store, "overtime_request", o3, "rejected")
    move_record(store, "overtime_request", o3, "worked")
    site = seeder.seed("site", name="North", capacity_seats=50)
    h1 = seeder.seed(
        "holiday", name="Founders Day", holiday_date="2026-05-01", site=site["id"], paid=True
    )
    seeder.seed("holiday", name="Winter Break", holiday_date="2026-12-25", paid=False)
    move_record(store, "holiday", h1, "observed")


def test_shift_cover_review_exact(store, seeder):
    seed_scheduling_review(seeder, store)
    expect_rows(
        report_result(store, "shift_cover_review"),
        "queue status shifts agents shift_minutes break_minutes first_start ",
        ("QUE-0001", "scheduled", 2, 2, 720, 45, "2026-01-16T08:00:00+00:00"),
        ("QUE-0002", "cancelled", 1, 1, 480, 30, "2026-01-17T08:00:00+00:00"),
        ("QUE-0002", "missed", 1, 1, 240, 60, "2026-01-10T08:00:00+00:00"),
    )


def test_agent_shift_load_review_exact(store, seeder):
    seed_scheduling_review(seeder, store)
    expect_rows(
        report_result(store, "agent_shift_load_review", as_of="2026-01-15"),
        "agent name upcoming_shifts upcoming_minutes missed_shifts absences ",
        ("AGT-0001", "Ann", 1, 480, 1, 2),
        ("AGT-0002", "Bob", 1, 240, 0, 1),
    )


def test_swap_fairness_review_exact(store, seeder):
    seed_scheduling_review(seeder, store)
    expect_rows(
        report_result(store, "swap_fairness_review"),
        "requester status swaps covers self_covers ",
        ("AGT-0001", "approved", 1, 1, 0),
        ("AGT-0002", "requested", 1, 1, 0),
    )


def test_absence_kind_review_exact(store, seeder):
    seed_scheduling_review(seeder, store)
    expect_rows(
        report_result(store, "absence_kind_review"),
        "kind status absences agents first_absence last_absence ",
        ("other", "reported", 1, 1, "2025-12-20", "2025-12-20"),
        ("sick", "reported", 1, 1, "2026-01-06", "2026-01-06"),
        ("sick", "verified", 1, 1, "2026-01-05", "2026-01-05"),
    )


def test_leave_liability_review_exact(store, seeder):
    seed_scheduling_review(seeder, store)
    expect_rows(
        report_result(store, "leave_liability_review"),
        "kind status requests days agents earliest_start latest_end ",
        ("annual", "approved", 1, 5, 1, "2026-02-01", "2026-02-05"),
        ("annual", "requested", 1, 3, 1, "2026-03-01", "2026-03-03"),
        ("sick", "taken", 1, 2, 1, "2026-01-02", "2026-01-03"),
    )


def test_overtime_load_review_exact(store, seeder):
    seed_scheduling_review(seeder, store)
    expect_rows(
        report_result(store, "overtime_load_review"),
        "agent status requests hours highest_multiplier weighted_hours ",
        ("AGT-0001", "approved", 1, 2, 50, 100),
        ("AGT-0001", "requested", 1, 3, 100, 300),
        ("AGT-0002", "worked", 1, 4, 25, 100),
    )


def test_holiday_cover_review_exact(store, seeder):
    seed_scheduling_review(seeder, store)
    expect_rows(
        report_result(store, "holiday_cover_review"),
        "site holidays paid_holidays observed first_holiday last_holiday ",
        ("SIT-0001", 1, 1, 1, "2026-05-01", "2026-05-01"),
        ("all-sites", 1, 0, 0, "2026-12-25", "2026-12-25"),
    )


def test_shift_break_ratio_review_exact(store, seeder):
    seed_scheduling_review(seeder, store)
    expect_rows(
        report_result(store, "shift_break_ratio_review"),
        "queue shifts shift_minutes break_minutes break_bp ",
        ("QUE-0002", 1, 240, 60, 2500),
        ("QUE-0001", 2, 720, 45, 625),
    )
