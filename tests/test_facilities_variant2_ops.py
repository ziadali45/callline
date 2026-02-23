"""Second variant scenario exact tests for the facilities group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_facilities_variant_ops import seed_facilities_variant


def seed_facilities_variant2(seeder, store):
    seed_facilities_variant(seeder, store)

    site = seeder.seed(
        "site",
        name="Southwest",
        city="Exeter",
        country="UK",
        capacity_seats=22,
        opened_on="2022-06-06",
    )
    move_record(store, "site", site, "active")
    fay = seeder.seed("agent", name="Fay", email="fay@example.test", employee_no="E-FAY")
    for status in ("training", "active"):
        move_record(store, "agent", fay, status)
    for label, owner, floor, statuses in (
        ("W-01", fay["id"], "2", ("assigned",)),
        ("W-02", None, "2", ("assigned", "maintenance")),
        ("W-03", None, "3", ()),
    ):
        values = {"site": site["id"], "label": label, "floor": floor}
        if owner is not None:
            values["agent"] = owner
        workstation = seeder.seed("workstation", **values)
        for status in statuses:
            move_record(store, "workstation", workstation, status)
    for serial, model, cost, statuses in (
        ("HS-20", "Pro", 24000, ("issued",)),
        ("HS-21", "Basic", 10000, ("issued", "repair")),
    ):
        headset = seeder.seed(
            "headset_asset",
            serial=serial,
            model=model,
            agent=fay["id"],
            purchased_on="2025-08-01",
            cost=cost,
        )
        for status in statuses:
            move_record(store, "headset_asset", headset, status)
    vendor = seeder.seed(
        "vendor",
        name="WestSupply",
        category="hardware",
        contact_email="sales@west.example",
        payment_terms_days=45,
    )
    vendor2 = seeder.seed(
        "vendor",
        name="DataCo",
        category="software",
        contact_email="sales@data.example",
        payment_terms_days=30,
    )
    for entry in (vendor, vendor2):
        move_record(store, "vendor", entry, "active")
    for product, seats, cost, expires in (
        ("Reporting", 15, 75000, "2026-09-01"),
        ("Dialler Pro", 25, 100000, "2026-06-01"),
    ):
        seeder.seed(
            "software_license",
            product=product,
            vendor=vendor2["id"],
            seats=seats,
            annual_cost=cost,
            expires_on=expires,
        )
    for entry, description, amount, statuses in (
        (vendor, "Desks", 70000, ("approved", "received")),
        (vendor2, "Reporting seats", 75000, ("approved",)),
    ):
        order = seeder.seed(
            "purchase_order",
            vendor=entry["id"],
            description=description,
            amount=amount,
            ordered_on="2026-01-09",
            expected_on="2026-01-23",
        )
        for status in statuses:
            move_record(store, "purchase_order", order, status)


def test_workstation_floor_mix_review_variant2_exact(store, seeder):
    seed_facilities_variant2(seeder, store)
    expect_rows(
        report_result(store, "workstation_floor_mix_review"),
        "site floor workstations assigned maintenance ",
        ("SIT-0001", "1", 2, 1, 1),
        ("SIT-0001", "2", 1, 0, 1),
        ("SIT-0002", "1", 1, 0, 0),
        ("SIT-0004", "3", 2, 1, 1),
        ("SIT-0004", "4", 1, 0, 0),
        ("SIT-0005", "2", 2, 1, 1),
        ("SIT-0005", "3", 1, 0, 0),
    )


def test_headset_model_cost_review_variant2_exact(store, seeder):
    seed_facilities_variant2(seeder, store)
    expect_rows(
        report_result(store, "headset_model_cost_review"),
        "model headsets total_cost avg_cost issued repair ",
        ("Pro", 4, 86000, 21500, 3, 1),
        ("Basic", 3, 27000, 9000, 0, 1),
    )


def test_licence_seat_cost_review_variant2_exact(store, seeder):
    seed_facilities_variant2(seeder, store)
    expect_rows(
        report_result(store, "licence_seat_cost_review"),
        "code product status seats annual_cost cost_per_seat expires_on ",
        ("LIC-0005", "QA Suite", "active", 10, 60000, 6000, "2026-03-01"),
        ("LIC-0006", "Reporting", "active", 15, 75000, 5000, "2026-09-01"),
        ("LIC-0004", "Analytics", "active", 20, 80000, 4000, "2026-08-01"),
        ("LIC-0007", "Dialler Pro", "active", 25, 100000, 4000, "2026-06-01"),
        ("LIC-0002", "Dialler", "active", 30, 90000, 3000, "2026-12-01"),
        ("LIC-0001", "CRM", "active", 50, 120000, 2400, "2026-02-01"),
        ("LIC-0003", "Legacy", "active", 5, 10000, 2000, "2025-12-31"),
    )


def test_vendor_terms_review_variant2_exact(store, seeder):
    seed_facilities_variant2(seeder, store)
    expect_rows(
        report_result(store, "vendor_terms_review"),
        "payment_terms_days vendors active categories ",
        (30, 3, 3, 2),
        (45, 2, 1, 2),
        (60, 1, 1, 1),
    )


def test_purchase_vendor_pipeline_review_variant2_exact(store, seeder):
    seed_facilities_variant2(seeder, store)
    expect_rows(
        report_result(store, "purchase_vendor_pipeline_review"),
        "vendor orders amount approved invoiced latest_expected ",
        ("VEN-0002", 1, 120000, 0, 1, "2025-12-15"),
        ("VEN-0001", 2, 100000, 2, 0, "2026-01-20"),
        ("VEN-0003", 1, 90000, 1, 0, "2026-01-22"),
        ("VEN-0004", 1, 80000, 0, 1, "2025-12-20"),
        ("VEN-0006", 1, 75000, 1, 0, "2026-01-23"),
        ("VEN-0005", 1, 70000, 0, 0, "2026-01-23"),
    )


def test_site_capacity_country_review_variant2_exact(store, seeder):
    seed_facilities_variant2(seeder, store)
    expect_rows(
        report_result(store, "site_capacity_country_review"),
        "country sites active_sites capacity_seats first_opened ",
        ("UK", 4, 4, 54, "2020-01-06"),
        ("IE", 1, 0, 6, "2024-05-01"),
    )


def test_site_occupancy_review_variant2_exact(store, seeder):
    seed_facilities_variant2(seeder, store)
    expect_rows(
        report_result(store, "site_occupancy_review"),
        "site name status capacity_seats workstations assigned available occupancy_bp ",
        ("SIT-0001", "North", "active", 10, 3, 1, 0, 1000),
        ("SIT-0002", "South", "active", 4, 1, 0, 1, 0),
        ("SIT-0003", "West", "planned", 6, 0, 0, 0, 0),
        ("SIT-0004", "East", "active", 18, 3, 1, 1, 555),
        ("SIT-0005", "Southwest", "active", 22, 3, 1, 1, 454),
    )


def test_workstation_floor_review_variant2_exact(store, seeder):
    seed_facilities_variant2(seeder, store)
    expect_rows(
        report_result(store, "workstation_floor_review"),
        "site floor workstations assigned maintenance agents ",
        ("SIT-0001", "1", 2, 1, 1, 2),
        ("SIT-0001", "2", 1, 0, 1, 0),
        ("SIT-0002", "1", 1, 0, 0, 0),
        ("SIT-0004", "3", 2, 1, 1, 1),
        ("SIT-0004", "4", 1, 0, 0, 0),
        ("SIT-0005", "2", 2, 1, 1, 1),
        ("SIT-0005", "3", 1, 0, 0, 0),
    )


def test_headset_asset_review_variant2_exact(store, seeder):
    seed_facilities_variant2(seeder, store)
    expect_rows(
        report_result(store, "headset_asset_review"),
        "model headsets issued in_repair in_stock total_cost dearest ",
        ("Basic", 3, 0, 1, 2, 27000, 10000),
        ("Pro", 4, 3, 1, 0, 86000, 24000),
    )


def test_software_licence_horizon_review_variant2_exact(store, seeder):
    seed_facilities_variant2(seeder, store)
    expect_rows(
        report_result(store, "software_licence_horizon_review", as_of="2026-01-15"),
        "horizon licences seats annual_cost earliest_expiry ",
        ("expired", 1, 5, 10000, "2025-12-31"),
        ("within_30d", 1, 50, 120000, "2026-02-01"),
        ("within_90d", 1, 10, 60000, "2026-03-01"),
        ("later", 4, 90, 345000, "2026-06-01"),
    )


def test_vendor_spend_review_variant2_exact(store, seeder):
    seed_facilities_variant2(seeder, store)
    expect_rows(
        report_result(store, "vendor_spend_review"),
        "vendor name status payment_terms_days orders order_total active_licences licence_cost ",
        ("VEN-0001", "TechSupply", "active", 30, 2, 100000, 1, 10000),
        ("VEN-0002", "SoftCo", "prospect", 45, 1, 120000, 2, 210000),
        ("VEN-0003", "EastSupply", "active", 30, 1, 90000, 0, 0),
        ("VEN-0004", "CloudCo", "active", 60, 1, 80000, 2, 140000),
        ("VEN-0005", "WestSupply", "active", 45, 1, 70000, 0, 0),
        ("VEN-0006", "DataCo", "active", 30, 1, 75000, 2, 175000),
    )


def test_purchase_order_pipeline_review_variant2_exact(store, seeder):
    seed_facilities_variant2(seeder, store)
    expect_rows(
        report_result(store, "purchase_order_pipeline_review", as_of="2026-01-15"),
        "status orders amount vendors earliest_expected overdue_expected ",
        ("approved", 4, 265000, 3, "2026-01-12", 1),
        ("invoiced", 2, 200000, 2, "2025-12-15", 2),
        ("received", 1, 70000, 1, "2026-01-23", 0),
    )


def test_agent_equipment_review_variant2_exact(store, seeder):
    seed_facilities_variant2(seeder, store)
    expect_rows(
        report_result(store, "agent_equipment_review"),
        "agent name workstations headsets headset_cost ",
        ("AGT-0001", "Ann", 1, 1, 20000),
        ("AGT-0002", "Bob", 0, 0, 0),
        ("AGT-0003", "Cara", 1, 1, 22000),
        ("AGT-0004", "Fay", 1, 1, 24000),
    )


def test_site_country_review_variant2_exact(store, seeder):
    seed_facilities_variant2(seeder, store)
    expect_rows(
        report_result(store, "site_country_review"),
        "country sites active_sites capacity_seats first_opened ",
        ("IE", 1, 0, 6, "2024-05-01"),
        ("UK", 4, 4, 54, "2020-01-06"),
    )
