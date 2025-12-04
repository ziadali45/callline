"""Review depth tests for the facilities group: exact cross-entity figures."""

from __future__ import annotations

from harness import (
    assert_desk_registered,
    cli_empty_reports,
    expect_rows,
    move_record,
    report_result,
)

REPORTS = [
    "site_occupancy_review",
    "workstation_floor_review",
    "headset_asset_review",
    "software_licence_horizon_review",
    "vendor_spend_review",
    "purchase_order_pipeline_review",
    "agent_equipment_review",
    "site_country_review",
]


def test_facilities_review_registered(store):
    assert_desk_registered(REPORTS, [], "facilities")


def test_facilities_review_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("site_occupancy_review", ()),
            ("workstation_floor_review", ()),
            ("headset_asset_review", ()),
            ("software_licence_horizon_review", ("--as-of", "2026-01-15")),
            ("vendor_spend_review", ()),
            ("purchase_order_pipeline_review", ("--as-of", "2026-01-15")),
            ("agent_equipment_review", ()),
            ("site_country_review", ()),
        ],
    )


def seed_facilities_review(seeder, store):

    north = seeder.seed(
        "site", name="North", city="Leeds", country="UK", capacity_seats=10, opened_on="2020-01-06"
    )
    south = seeder.seed(
        "site", name="South", city="Bristol", country="UK", capacity_seats=4, opened_on="2022-03-01"
    )
    seeder.seed(
        "site", name="West", city="Galway", country="IE", capacity_seats=6, opened_on="2024-05-01"
    )
    move_record(store, "site", north, "active")
    move_record(store, "site", south, "active")
    ann = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    bob = seeder.seed("agent", name="Bob", email="bob@example.test", employee_no="E-BOB")
    for agent in (ann, bob):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    w1 = seeder.seed("workstation", site=north["id"], label="N-01", agent=ann["id"], floor="1")
    w2 = seeder.seed("workstation", site=north["id"], label="N-02", agent=bob["id"], floor="1")
    w3 = seeder.seed("workstation", site=north["id"], label="N-03", floor="2")
    seeder.seed("workstation", site=south["id"], label="S-01", floor="1")
    move_record(store, "workstation", w1, "assigned")
    move_record(store, "workstation", w2, "assigned")
    move_record(store, "workstation", w2, "maintenance")
    move_record(store, "workstation", w3, "assigned")
    move_record(store, "workstation", w3, "maintenance")
    h1 = seeder.seed(
        "headset_asset",
        serial="HS-1",
        model="Pro",
        agent=ann["id"],
        purchased_on="2025-01-10",
        cost=20000,
    )
    h2 = seeder.seed(
        "headset_asset",
        serial="HS-2",
        model="Pro",
        agent=bob["id"],
        purchased_on="2025-02-10",
        cost=20000,
    )
    seeder.seed("headset_asset", serial="HS-3", model="Basic", purchased_on="2024-06-01", cost=8000)
    move_record(store, "headset_asset", h1, "issued")
    move_record(store, "headset_asset", h2, "issued")
    move_record(store, "headset_asset", h2, "repair")
    vendor = seeder.seed(
        "vendor",
        name="TechSupply",
        category="hardware",
        contact_email="sales@tech.example",
        payment_terms_days=30,
    )
    vendor2 = seeder.seed(
        "vendor",
        name="SoftCo",
        category="software",
        contact_email="sales@soft.example",
        payment_terms_days=45,
    )
    move_record(store, "vendor", vendor, "active")
    seeder.seed(
        "software_license",
        product="CRM",
        vendor=vendor2["id"],
        seats=50,
        annual_cost=120000,
        expires_on="2026-02-01",
    )
    seeder.seed(
        "software_license",
        product="Dialler",
        vendor=vendor2["id"],
        seats=30,
        annual_cost=90000,
        expires_on="2026-12-01",
    )
    seeder.seed(
        "software_license",
        product="Legacy",
        vendor=vendor["id"],
        seats=5,
        annual_cost=10000,
        expires_on="2025-12-31",
    )
    p1 = seeder.seed(
        "purchase_order",
        vendor=vendor["id"],
        description="Headsets",
        amount=40000,
        ordered_on="2026-01-05",
        expected_on="2026-01-12",
    )
    p2 = seeder.seed(
        "purchase_order",
        vendor=vendor["id"],
        description="Chairs",
        amount=60000,
        ordered_on="2026-01-06",
        expected_on="2026-01-20",
    )
    p3 = seeder.seed(
        "purchase_order",
        vendor=vendor2["id"],
        description="Licences",
        amount=120000,
        ordered_on="2025-12-01",
        expected_on="2025-12-15",
    )
    move_record(store, "purchase_order", p1, "approved")
    move_record(store, "purchase_order", p2, "approved")
    move_record(store, "purchase_order", p3, "approved")
    move_record(store, "purchase_order", p3, "received")
    move_record(store, "purchase_order", p3, "invoiced")


def test_site_occupancy_review_exact(store, seeder):
    seed_facilities_review(seeder, store)
    expect_rows(
        report_result(store, "site_occupancy_review"),
        "site name status capacity_seats workstations assigned available occupancy_bp ",
        ("SIT-0001", "North", "active", 10, 3, 1, 0, 1000),
        ("SIT-0002", "South", "active", 4, 1, 0, 1, 0),
        ("SIT-0003", "West", "planned", 6, 0, 0, 0, 0),
    )


def test_workstation_floor_review_exact(store, seeder):
    seed_facilities_review(seeder, store)
    expect_rows(
        report_result(store, "workstation_floor_review"),
        "site floor workstations assigned maintenance agents ",
        ("SIT-0001", "1", 2, 1, 1, 2),
        ("SIT-0001", "2", 1, 0, 1, 0),
        ("SIT-0002", "1", 1, 0, 0, 0),
    )


def test_headset_asset_review_exact(store, seeder):
    seed_facilities_review(seeder, store)
    expect_rows(
        report_result(store, "headset_asset_review"),
        "model headsets issued in_repair in_stock total_cost dearest ",
        ("Basic", 1, 0, 0, 1, 8000, 8000),
        ("Pro", 2, 1, 1, 0, 40000, 20000),
    )


def test_software_licence_horizon_review_exact(store, seeder):
    seed_facilities_review(seeder, store)
    expect_rows(
        report_result(store, "software_licence_horizon_review", as_of="2026-01-15"),
        "horizon licences seats annual_cost earliest_expiry ",
        ("expired", 1, 5, 10000, "2025-12-31"),
        ("within_30d", 1, 50, 120000, "2026-02-01"),
        ("later", 1, 30, 90000, "2026-12-01"),
    )


def test_vendor_spend_review_exact(store, seeder):
    seed_facilities_review(seeder, store)
    expect_rows(
        report_result(store, "vendor_spend_review"),
        "vendor name status payment_terms_days orders order_total active_licences licence_cost ",
        ("VEN-0001", "TechSupply", "active", 30, 2, 100000, 1, 10000),
        ("VEN-0002", "SoftCo", "prospect", 45, 1, 120000, 2, 210000),
    )


def test_purchase_order_pipeline_review_exact(store, seeder):
    seed_facilities_review(seeder, store)
    expect_rows(
        report_result(store, "purchase_order_pipeline_review", as_of="2026-01-15"),
        "status orders amount vendors earliest_expected overdue_expected ",
        ("approved", 2, 100000, 1, "2026-01-12", 1),
        ("invoiced", 1, 120000, 1, "2025-12-15", 1),
    )


def test_agent_equipment_review_exact(store, seeder):
    seed_facilities_review(seeder, store)
    expect_rows(
        report_result(store, "agent_equipment_review"),
        "agent name workstations headsets headset_cost ",
        ("AGT-0001", "Ann", 1, 1, 20000),
        ("AGT-0002", "Bob", 0, 0, 0),
    )


def test_site_country_review_exact(store, seeder):
    seed_facilities_review(seeder, store)
    expect_rows(
        report_result(store, "site_country_review"),
        "country sites active_sites capacity_seats first_opened ",
        ("IE", 1, 0, 6, "2024-05-01"),
        ("UK", 2, 2, 14, "2020-01-06"),
    )
