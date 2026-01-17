"""Second review depth tests for the scheduling group: exact figures."""

from __future__ import annotations

from harness import assert_desk_registered, cli_empty_reports, expect_rows, report_result
from test_scheduling_review_ops import seed_scheduling_review

REPORTS = [
    "shift_queue_load_review",
    "swap_outcome_review",
    "absence_cause_mix_review",
    "leave_kind_balance_review",
    "overtime_multiplier_review",
    "holiday_site_review",
]


def test_scheduling_review2_registered(store):
    assert_desk_registered(REPORTS, [], "scheduling")


def test_scheduling_review2_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("shift_queue_load_review", ()),
            ("swap_outcome_review", ()),
            ("absence_cause_mix_review", ()),
            ("leave_kind_balance_review", ()),
            ("overtime_multiplier_review", ()),
            ("holiday_site_review", ()),
        ],
    )


def test_shift_queue_load_review_exact(store, seeder):
    seed_scheduling_review(seeder, store)
    expect_rows(
        report_result(store, "shift_queue_load_review"),
        "queue shifts scheduled completed break_minutes agents",
        ("QUE-0001", 2, 2, 0, 45, 2),
        ("QUE-0002", 2, 0, 0, 90, 2),
    )


def test_swap_outcome_review_exact(store, seeder):
    seed_scheduling_review(seeder, store)
    expect_rows(
        report_result(store, "swap_outcome_review"),
        "status swaps requesters covers",
        ("approved", 1, 1, 1),
        ("requested", 1, 1, 1),
    )


def test_absence_cause_mix_review_exact(store, seeder):
    seed_scheduling_review(seeder, store)
    expect_rows(
        report_result(store, "absence_cause_mix_review"),
        "kind absences verified agents first_date last_date",
        ("other", 1, 0, 1, "2025-12-20", "2025-12-20"),
        ("sick", 2, 1, 2, "2026-01-05", "2026-01-06"),
    )


def test_leave_kind_balance_review_exact(store, seeder):
    seed_scheduling_review(seeder, store)
    expect_rows(
        report_result(store, "leave_kind_balance_review"),
        "kind status requests days agents",
        ("annual", "approved", 1, 5, 1),
        ("annual", "requested", 1, 3, 1),
        ("sick", "taken", 1, 2, 1),
    )


def test_overtime_multiplier_review_exact(store, seeder):
    seed_scheduling_review(seeder, store)
    expect_rows(
        report_result(store, "overtime_multiplier_review"),
        "rate_multiplier_pct requests hours worked agents",
        (25, 1, 4, 1, 1),
        (50, 1, 2, 0, 1),
        (100, 1, 3, 0, 1),
    )


def test_holiday_site_review_exact(store, seeder):
    seed_scheduling_review(seeder, store)
    expect_rows(
        report_result(store, "holiday_site_review"),
        "site holidays paid_holidays observed first_holiday",
        ("SIT-0001", 1, 1, 1, "2026-05-01"),
    )
