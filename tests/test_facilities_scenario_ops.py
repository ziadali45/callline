"""Scenario-exact audit tests for the facilities group."""

from __future__ import annotations

from harness import report_result


def test_site_scenario_exact(store, seeder):
    record = seeder.seed("site")
    ledger = report_result(store, "site_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "site_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "site_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_capacity_seats"] >= (record["capacity_seats"] or 0)


def test_workstation_scenario_exact(store, seeder):
    record = seeder.seed("workstation")
    ledger = report_result(store, "workstation_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "workstation_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])


def test_headset_asset_scenario_exact(store, seeder):
    record = seeder.seed("headset_asset")
    ledger = report_result(store, "headset_asset_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "headset_asset_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "headset_asset_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_cost"] >= (record["cost"] or 0)


def test_software_license_scenario_exact(store, seeder):
    record = seeder.seed("software_license")
    ledger = report_result(store, "software_license_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "software_license_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "software_license_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_seats"] >= (record["seats"] or 0)
    assert profile["total_annual_cost"] >= (record["annual_cost"] or 0)


def test_vendor_scenario_exact(store, seeder):
    record = seeder.seed("vendor")
    ledger = report_result(store, "vendor_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "vendor_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "vendor_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_payment_terms_days"] >= (record["payment_terms_days"] or 0)


def test_purchase_order_scenario_exact(store, seeder):
    record = seeder.seed("purchase_order")
    ledger = report_result(store, "purchase_order_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "purchase_order_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "purchase_order_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_amount"] >= (record["amount"] or 0)
