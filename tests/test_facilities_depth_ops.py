"""Exact-figure scenarios for facilities depth reports."""

import callline.reports_facilities_depth  # noqa: F401
from harness import assert_reports_empty_quiet, named_agent, report_result, row_tuples, walk_record

REPORT_NAMES = [
    "site_capacity_load",
    "workstation_floor_mix",
    "headset_model_load",
    "licence_vendor_exposure",
    "vendor_category_terms",
    "purchase_order_vendor_load",
    "site_asset_depth",
    "agent_equipment_depth",
]


def test_empty_quiet(store):
    assert_reports_empty_quiet(store, REPORT_NAMES, "2026-02-15")


def test_reports_exact(store, seeder):
    site = seeder.seed("site", name="North", city="Leeds", country="GB", capacity_seats=100)
    walk_record(store, "site", site, "active")
    maya = named_agent(seeder, "Maya")
    desk = seeder.seed("workstation", site=site["id"], label="A1", agent=maya["id"], floor="2")
    walk_record(store, "workstation", desk, "assigned")
    headset = seeder.seed("headset_asset", serial="H1", model="Pro", agent=maya["id"], cost=12000)
    walk_record(store, "headset_asset", headset, "issued")
    vendor = seeder.seed("vendor", name="SupplyCo", category="hardware", payment_terms_days=30)
    walk_record(store, "vendor", vendor, "active")
    seeder.seed(
        "software_license",
        product="CRM",
        vendor=vendor["id"],
        seats=50,
        annual_cost=600000,
        expires_on="2027-01-01",
    )
    seeder.seed("purchase_order", vendor=vendor["id"], description="desks", amount=50000)
    assert row_tuples(
        report_result(store, "site_capacity_load"),
        "site city capacity_seats workstations assigned status",
    ) == [("North", "Leeds", 100, 1, 1, "active")]
    assert report_result(store, "workstation_floor_mix")["rows"][0]["assigned"] == 1
    assert report_result(store, "headset_model_load")["rows"][0]["cost_cents"] == 12000
    assert report_result(store, "licence_vendor_exposure")["rows"][0]["seats"] == 50
    assert report_result(store, "vendor_category_terms")["rows"][0]["avg_terms_x100"] == 3000
    assert report_result(store, "purchase_order_vendor_load")["rows"][0]["amount_cents"] == 50000
    assert report_result(store, "site_asset_depth")["rows"][0]["workstations"] == 1
    assert row_tuples(
        report_result(store, "agent_equipment_depth"), "agent workstations headsets extensions"
    ) == [("Maya", 1, 1, 0)]
