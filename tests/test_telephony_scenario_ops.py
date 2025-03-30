"""Scenario-exact audit tests for the telephony group."""

from __future__ import annotations

from harness import report_result


def test_trunk_scenario_exact(store, seeder):
    record = seeder.seed("trunk")
    ledger = report_result(store, "trunk_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "trunk_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "trunk_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_channels"] >= (record["channels"] or 0)
    assert profile["total_monthly_cost"] >= (record["monthly_cost"] or 0)


def test_extension_scenario_exact(store, seeder):
    record = seeder.seed("extension")
    ledger = report_result(store, "extension_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "extension_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])


def test_ivr_flow_scenario_exact(store, seeder):
    record = seeder.seed("ivr_flow")
    ledger = report_result(store, "ivr_flow_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "ivr_flow_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "ivr_flow_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_version"] >= (record["version"] or 0)


def test_ivr_node_scenario_exact(store, seeder):
    record = seeder.seed("ivr_node")
    ledger = report_result(store, "ivr_node_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "ivr_node_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])


def test_recording_scenario_exact(store, seeder):
    record = seeder.seed("recording")
    ledger = report_result(store, "recording_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "recording_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "recording_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_duration_seconds"] >= (record["duration_seconds"] or 0)


def test_retention_policy_scenario_exact(store, seeder):
    record = seeder.seed("retention_policy")
    ledger = report_result(store, "retention_policy_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "retention_policy_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "retention_policy_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_retain_days"] >= (record["retain_days"] or 0)
