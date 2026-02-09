"""Variant scenario exact tests for the facilities group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_facilities_review_ops import seed_facilities_review


def seed_facilities_variant(seeder, store):
    seed_facilities_review(seeder, store)

    site = seeder.seed(
        "site", name="East", city="York", country="UK", capacity_seats=18, opened_on="2023-04-03"
    )
    move_record(store, "site", site, "active")
    cara = seeder.seed("agent", name="Cara", email="cara@example.test", employee_no="E-CARA")
    move_record(store, "agent", cara, "training")
    move_record(store, "agent", cara, "active")
    workstation = seeder.seed(
        "workstation", site=site["id"], label="E-01", agent=cara["id"], floor="3"
    )
    workstation2 = seeder.seed("workstation", site=site["id"], label="E-02", floor="3")
    seeder.seed("workstation", site=site["id"], label="E-03", floor="4")
    move_record(store, "workstation", workstation, "assigned")
    move_record(store, "workstation", workstation2, "assigned")
    move_record(store, "workstation", workstation2, "maintenance")
    headset = seeder.seed(
        "headset_asset",
        serial="HS-9",
        model="Pro",
        agent=cara["id"],
        purchased_on="2025-09-01",
        cost=22000,
    )
    move_record(store, "headset_asset", headset, "issued")
    seeder.seed(
        "headset_asset", serial="HS-10", model="Basic", purchased_on="2025-10-01", cost=9000
    )
    vendor = seeder.seed(
        "vendor",
        name="EastSupply",
        category="hardware",
        contact_email="sales@east.example",
        payment_terms_days=30,
    )
    move_record(store, "vendor", vendor, "active")
    vendor2 = seeder.seed(
        "vendor",
        name="CloudCo",
        category="software",
        contact_email="sales@cloud.example",
        payment_terms_days=60,
    )
    move_record(store, "vendor", vendor2, "active")
    seeder.seed(
        "software_license",
        product="Analytics",
        vendor=vendor2["id"],
        seats=20,
        annual_cost=80000,
        expires_on="2026-08-01",
    )
    seeder.seed(
        "software_license",
        product="QA Suite",
        vendor=vendor2["id"],
        seats=10,
        annual_cost=60000,
        expires_on="2026-03-01",
    )
    order = seeder.seed(
        "purchase_order",
        vendor=vendor["id"],
        description="Workstations",
        amount=90000,
        ordered_on="2026-01-08",
        expected_on="2026-01-22",
    )
    move_record(store, "purchase_order", order, "approved")
    order2 = seeder.seed(
        "purchase_order",
        vendor=vendor2["id"],
        description="Analytics seats",
        amount=80000,
        ordered_on="2025-12-10",
        expected_on="2025-12-20",
    )
    for status in ("approved", "received", "invoiced"):
        move_record(store, "purchase_order", order2, status)


def test_workstation_floor_mix_review_variant_exact(store, seeder):
    seed_facilities_variant(seeder, store)
    expect_rows(
        report_result(store, "workstation_floor_mix_review"),
        "site floor workstations assigned maintenance ",
        ("SIT-0001", "1", 2, 1, 1),
        ("SIT-0001", "2", 1, 0, 1),
        ("SIT-0002", "1", 1, 0, 0),
        ("SIT-0004", "3", 2, 1, 1),
        ("SIT-0004", "4", 1, 0, 0),
    )


def test_headset_model_cost_review_variant_exact(store, seeder):
    seed_facilities_variant(seeder, store)
    expect_rows(
        report_result(store, "headset_model_cost_review"),
        "model headsets total_cost avg_cost issued repair ",
        ("Pro", 3, 62000, 20666, 2, 1),
        ("Basic", 2, 17000, 8500, 0, 0),
    )


def test_licence_seat_cost_review_variant_exact(store, seeder):
    seed_facilities_variant(seeder, store)
    expect_rows(
        report_result(store, "licence_seat_cost_review"),
        "code product status seats annual_cost cost_per_seat expires_on ",
        ("LIC-0005", "QA Suite", "active", 10, 60000, 6000, "2026-03-01"),
        ("LIC-0004", "Analytics", "active", 20, 80000, 4000, "2026-08-01"),
        ("LIC-0002", "Dialler", "active", 30, 90000, 3000, "2026-12-01"),
        ("LIC-0001", "CRM", "active", 50, 120000, 2400, "2026-02-01"),
        ("LIC-0003", "Legacy", "active", 5, 10000, 2000, "2025-12-31"),
    )


def test_vendor_terms_review_variant_exact(store, seeder):
    seed_facilities_variant(seeder, store)
    expect_rows(
        report_result(store, "vendor_terms_review"),
        "payment_terms_days vendors active categories ",
        (30, 2, 2, 1),
        (45, 1, 0, 1),
        (60, 1, 1, 1),
    )


def test_purchase_vendor_pipeline_review_variant_exact(store, seeder):
    seed_facilities_variant(seeder, store)
    expect_rows(
        report_result(store, "purchase_vendor_pipeline_review"),
        "vendor orders amount approved invoiced latest_expected ",
        ("VEN-0002", 1, 120000, 0, 1, "2025-12-15"),
        ("VEN-0001", 2, 100000, 2, 0, "2026-01-20"),
        ("VEN-0003", 1, 90000, 1, 0, "2026-01-22"),
        ("VEN-0004", 1, 80000, 0, 1, "2025-12-20"),
    )


def test_site_capacity_country_review_variant_exact(store, seeder):
    seed_facilities_variant(seeder, store)
    expect_rows(
        report_result(store, "site_capacity_country_review"),
        "country sites active_sites capacity_seats first_opened ",
        ("UK", 3, 3, 32, "2020-01-06"),
        ("IE", 1, 0, 6, "2024-05-01"),
    )
