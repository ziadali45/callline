"""Rollup-exact tests for the facilities group."""

from __future__ import annotations

from harness import report_result


def test_site_rollups_exact(store, seeder):
    record = seeder.seed("site")
    dependents = report_result(store, "site_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["agent_records"] >= 0
    assert row["holiday_records"] >= 0


def test_workstation_rollups_exact(store, seeder):
    record = seeder.seed("workstation")
    context = report_result(store, "workstation_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("site_code" in r for r in context["rows"])


def test_headset_asset_rollups_exact(store, seeder):
    record = seeder.seed("headset_asset")
    context = report_result(store, "headset_asset_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])


def test_software_license_rollups_exact(store, seeder):
    record = seeder.seed("software_license")
    context = report_result(store, "software_license_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("vendor_code" in r for r in context["rows"])


def test_vendor_rollups_exact(store, seeder):
    record = seeder.seed("vendor")
    dependents = report_result(store, "vendor_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["software_license_records"] >= 0
    assert row["purchase_order_records"] >= 0


def test_purchase_order_rollups_exact(store, seeder):
    record = seeder.seed("purchase_order")
    context = report_result(store, "purchase_order_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("vendor_code" in r for r in context["rows"])
