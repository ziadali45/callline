"""Second review depth tests for the workforce group: exact figures."""

from __future__ import annotations

from harness import assert_desk_registered, cli_empty_reports, expect_rows, report_result
from test_workforce_review_ops import seed_workforce_review

REPORTS = [
    "forecast_workload_review",
    "staffing_shrinkage_band_review",
    "adherence_kind_minutes_review",
    "aux_code_category_review",
    "break_agent_minutes_review",
    "service_snapshot_queue_review",
]


def test_workforce_review2_registered(store):
    assert_desk_registered(REPORTS, [], "workforce")


def test_workforce_review2_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("forecast_workload_review", ()),
            ("staffing_shrinkage_band_review", ()),
            ("adherence_kind_minutes_review", ()),
            ("aux_code_category_review", ()),
            ("break_agent_minutes_review", ()),
            ("service_snapshot_queue_review", ()),
        ],
    )


def test_forecast_workload_review_exact(store, seeder):
    seed_workforce_review(seeder, store)
    expect_rows(
        report_result(store, "forecast_workload_review"),
        "queue forecast_date intervals expected_contacts workload_seconds published",
        ("QUE-0001", "2026-01-16", 2, 150, 42000, 2),
        ("QUE-0002", "2026-01-16", 1, 20, 12000, 0),
    )


def test_staffing_shrinkage_band_review_exact(store, seeder):
    seed_workforce_review(seeder, store)
    expect_rows(
        report_result(store, "staffing_shrinkage_band_review"),
        "band plans required_agents planned_agents",
        ("15-29", 2, 15, 19),
        ("below_15", 1, 99, 99),
    )


def test_adherence_kind_minutes_review_exact(store, seeder):
    seed_workforce_review(seeder, store)
    expect_rows(
        report_result(store, "adherence_kind_minutes_review"),
        "kind events minutes confirmed excused agents",
        ("late_login", 2, 17, 1, 0, 2),
        ("long_break", 1, 20, 0, 1, 1),
    )


def test_aux_code_category_review_exact(store, seeder):
    seed_workforce_review(seeder, store)
    expect_rows(
        report_result(store, "aux_code_category_review"),
        "category codes paid_codes total_max_minutes largest_max",
        ("break", 1, 0, 60, 60),
        ("work", 1, 1, 60, 60),
    )


def test_break_agent_minutes_review_exact(store, seeder):
    seed_workforce_review(seeder, store)
    expect_rows(
        report_result(store, "break_agent_minutes_review"),
        "agent breaks minutes flagged longest_break",
        ("AGT-0001", 2, 45, 1, 45),
        ("AGT-0002", 1, 20, 0, 20),
    )


def test_service_snapshot_queue_review_exact(store, seeder):
    seed_workforce_review(seeder, store)
    expect_rows(
        report_result(store, "service_snapshot_queue_review"),
        "queue snapshots offered answered abandoned answered_bp",
        ("QUE-0001", 2, 150, 130, 20, 8666),
        ("QUE-0002", 1, 20, 20, 0, 10000),
    )
