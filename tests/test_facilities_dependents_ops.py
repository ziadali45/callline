"""Dependent rollups and second-edge guards for the facilities group."""

from __future__ import annotations

import pytest

from harness import act, refused, report_result

REPORTS = [
    "site_dependents_audit",
    "workstation_parent_context_audit",
    "headset_asset_parent_context_audit",
    "software_license_parent_context_audit",
    "vendor_dependents_audit",
    "purchase_order_parent_context_audit",
]
ENTITIES = ["site", "workstation", "headset_asset", "software_license", "vendor", "purchase_order"]
ACTIONS = [
    ("site_audit_active_guard", "site", "planned", "active"),
    ("workstation_audit_assigned_guard", "workstation", "available", "assigned"),
    ("headset_asset_audit_issued_guard", "headset_asset", "in_stock", "issued"),
    ("software_license_audit_expiring_guard", "software_license", "active", "expiring"),
    ("purchase_order_audit_approved_guard", "purchase_order", "draft", "approved"),
]


def test_dependents_reports_empty_quiet(store):
    for name in REPORTS:
        result = report_result(store, name)
        assert result["rows"] == [] and result["alerts"] == 0, name


def test_dependents_reports_seeded(store, seeder):
    for entity in ENTITIES:
        seeder.seed(entity)
    for name in REPORTS:
        result = report_result(store, name)
        assert result["row_count"] >= 1, name
        assert all("records" in row for row in result["rows"]), name
        assert sum(row["records"] for row in result["rows"]) >= 1, name


@pytest.mark.parametrize("name,entity,allowed,target", ACTIONS)
def test_second_edge_guarded_move(store, seeder, name, entity, allowed, target):
    record = seeder.seed(entity)
    assert record["status"] == allowed
    result = act(store, name, **{entity: record["code"], "reason": "dependent review done"})
    assert result["status"] == target and result[entity] == record["code"]
    refused(
        f"{entity}_not_{allowed}",
        act,
        store,
        name,
        **{entity: record["code"], "reason": "dependent review done"},
    )


def test_site_dependents_exact(store, seeder):
    record = seeder.seed("site")
    ledger = report_result(store, "site_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_workstation_dependents_exact(store, seeder):
    record = seeder.seed("workstation")
    ledger = report_result(store, "workstation_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_headset_asset_dependents_exact(store, seeder):
    record = seeder.seed("headset_asset")
    ledger = report_result(store, "headset_asset_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_software_license_dependents_exact(store, seeder):
    record = seeder.seed("software_license")
    ledger = report_result(store, "software_license_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_vendor_dependents_exact(store, seeder):
    record = seeder.seed("vendor")
    ledger = report_result(store, "vendor_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_purchase_order_dependents_exact(store, seeder):
    record = seeder.seed("purchase_order")
    ledger = report_result(store, "purchase_order_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]
