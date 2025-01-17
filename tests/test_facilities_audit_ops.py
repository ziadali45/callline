"""Audit depth tests for the facilities group: exact ledgers and guarded moves."""

from __future__ import annotations

import pytest

from harness import act, move_record, refused, report_result

REPORTS = [
    "site_status_ledger_audit",
    "site_by_name_audit",
    "site_numeric_profile_audit",
    "site_opened_on_horizon_audit",
    "workstation_status_ledger_audit",
    "workstation_by_label_audit",
    "workstation_reference_audit",
    "headset_asset_status_ledger_audit",
    "headset_asset_by_serial_audit",
    "headset_asset_numeric_profile_audit",
    "headset_asset_purchased_on_horizon_audit",
    "headset_asset_reference_audit",
    "software_license_status_ledger_audit",
    "software_license_by_product_audit",
    "software_license_numeric_profile_audit",
    "software_license_expires_on_horizon_audit",
    "software_license_reference_audit",
    "vendor_status_ledger_audit",
    "vendor_by_name_audit",
    "vendor_numeric_profile_audit",
    "purchase_order_status_ledger_audit",
    "purchase_order_by_description_audit",
    "purchase_order_numeric_profile_audit",
    "purchase_order_ordered_on_horizon_audit",
    "purchase_order_reference_audit",
]
ENTITIES = ["site", "workstation", "headset_asset", "software_license", "vendor", "purchase_order"]
ACTIONS = [
    ("site_audit_closed_guard", "site", ["active"], "closed"),
    ("workstation_audit_available_guard", "workstation", ["maintenance"], "available"),
    ("headset_asset_audit_in_stock_guard", "headset_asset", ["repair"], "in_stock"),
    (
        "software_license_audit_cancelled_guard",
        "software_license",
        ["expiring", "expired"],
        "cancelled",
    ),
    ("vendor_audit_active_guard", "vendor", ["active", "suspended"], "active"),
    (
        "purchase_order_audit_cancelled_guard",
        "purchase_order",
        ["approved", "received", "invoiced"],
        "cancelled",
    ),
]


def test_audit_reports_empty_quiet(store):
    for name in REPORTS:
        params = {"as_of": "2026-01-15"} if "horizon" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name


def test_audit_status_ledgers_exact(store, seeder):
    for entity in ENTITIES:
        record = seeder.seed(entity)
        result = report_result(store, f"{entity}_status_ledger_audit")
        rows = [row for row in result["rows"] if row["status"] == record["status"]]
        assert rows and rows[0]["records"] >= 1, entity
        assert sum(row["share_bp"] for row in result["rows"]) >= 9990, entity
        assert rows[0]["codes"] == rows[0]["records"], entity


def test_audit_reports_seeded_rows(store, seeder):
    for entity in ENTITIES:
        seeder.seed(entity)
    for name in REPORTS:
        params = {"as_of": "2026-01-15"} if "horizon" in name else {}
        result = report_result(store, name, **params)
        assert result["row_count"] >= 1, name
        assert all("records" in row for row in result["rows"]), name


@pytest.mark.parametrize("name,entity,path,target", ACTIONS)
def test_audit_guarded_move(store, seeder, name, entity, path, target):
    record = seeder.seed(entity)
    for step in path:
        record = move_record(store, entity, record, step)
    result = act(store, name, **{entity: record["code"], "reason": "audit review complete"})
    assert result["status"] == target
    assert result[entity] == record["code"]


@pytest.mark.parametrize("name,entity,path,target", ACTIONS)
def test_audit_guarded_move_refusals(store, seeder, name, entity, path, target):
    record = seeder.seed(entity)
    refused(
        f"{entity}_reason_short",
        act,
        store,
        name,
        **{entity: record["code"], "reason": "short"},
    )
