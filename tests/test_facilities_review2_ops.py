"""Second review depth tests for the facilities group: exact figures."""

from __future__ import annotations

from harness import assert_desk_registered, cli_empty_reports, expect_rows, report_result
from test_facilities_review_ops import seed_facilities_review

REPORTS = [
    "workstation_floor_mix_review",
    "headset_model_cost_review",
    "licence_seat_cost_review",
    "vendor_terms_review",
    "purchase_vendor_pipeline_review",
    "site_capacity_country_review",
]


def test_facilities_review2_registered(store):
    assert_desk_registered(REPORTS, [], "facilities")


def test_facilities_review2_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("workstation_floor_mix_review", ()),
            ("headset_model_cost_review", ()),
            ("licence_seat_cost_review", ()),
            ("vendor_terms_review", ()),
            ("purchase_vendor_pipeline_review", ()),
            ("site_capacity_country_review", ()),
        ],
    )


def test_workstation_floor_mix_review_exact(store, seeder):
    seed_facilities_review(seeder, store)
    expect_rows(
        report_result(store, "workstation_floor_mix_review"),
        "site floor workstations assigned maintenance",
        ("SIT-0001", "1", 2, 1, 1),
        ("SIT-0001", "2", 1, 0, 1),
        ("SIT-0002", "1", 1, 0, 0),
    )


def test_headset_model_cost_review_exact(store, seeder):
    seed_facilities_review(seeder, store)
    expect_rows(
        report_result(store, "headset_model_cost_review"),
        "model headsets total_cost avg_cost issued repair",
        ("Pro", 2, 40000, 20000, 1, 1),
        ("Basic", 1, 8000, 8000, 0, 0),
    )


def test_licence_seat_cost_review_exact(store, seeder):
    seed_facilities_review(seeder, store)
    expect_rows(
        report_result(store, "licence_seat_cost_review"),
        "code product status seats annual_cost cost_per_seat expires_on",
        ("LIC-0002", "Dialler", "active", 30, 90000, 3000, "2026-12-01"),
        ("LIC-0001", "CRM", "active", 50, 120000, 2400, "2026-02-01"),
        ("LIC-0003", "Legacy", "active", 5, 10000, 2000, "2025-12-31"),
    )


def test_vendor_terms_review_exact(store, seeder):
    seed_facilities_review(seeder, store)
    expect_rows(
        report_result(store, "vendor_terms_review"),
        "payment_terms_days vendors active categories",
        (30, 1, 1, 1),
        (45, 1, 0, 1),
    )


def test_purchase_vendor_pipeline_review_exact(store, seeder):
    seed_facilities_review(seeder, store)
    expect_rows(
        report_result(store, "purchase_vendor_pipeline_review"),
        "vendor orders amount approved invoiced latest_expected",
        ("VEN-0002", 1, 120000, 0, 1, "2025-12-15"),
        ("VEN-0001", 2, 100000, 2, 0, "2026-01-20"),
    )


def test_site_capacity_country_review_exact(store, seeder):
    seed_facilities_review(seeder, store)
    expect_rows(
        report_result(store, "site_capacity_country_review"),
        "country sites active_sites capacity_seats first_opened",
        ("UK", 2, 2, 14, "2020-01-06"),
        ("IE", 1, 0, 6, "2024-05-01"),
    )
