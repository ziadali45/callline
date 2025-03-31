"""Scenario-exact audit tests for the workforce group."""

from __future__ import annotations

from harness import report_result


def test_forecast_scenario_exact(store, seeder):
    record = seeder.seed("forecast")
    ledger = report_result(store, "forecast_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "forecast_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "forecast_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_expected_contacts"] >= (record["expected_contacts"] or 0)
    assert profile["total_expected_aht_seconds"] >= (record["expected_aht_seconds"] or 0)


def test_staffing_plan_scenario_exact(store, seeder):
    record = seeder.seed("staffing_plan")
    ledger = report_result(store, "staffing_plan_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "staffing_plan_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "staffing_plan_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_required_agents"] >= (record["required_agents"] or 0)
    assert profile["total_planned_agents"] >= (record["planned_agents"] or 0)


def test_adherence_event_scenario_exact(store, seeder):
    record = seeder.seed("adherence_event")
    ledger = report_result(store, "adherence_event_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "adherence_event_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "adherence_event_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_minutes"] >= (record["minutes"] or 0)


def test_aux_code_scenario_exact(store, seeder):
    record = seeder.seed("aux_code")
    ledger = report_result(store, "aux_code_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "aux_code_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "aux_code_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_max_minutes"] >= (record["max_minutes"] or 0)


def test_break_entry_scenario_exact(store, seeder):
    record = seeder.seed("break_entry")
    ledger = report_result(store, "break_entry_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "break_entry_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "break_entry_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_minutes"] >= (record["minutes"] or 0)


def test_service_snapshot_scenario_exact(store, seeder):
    record = seeder.seed("service_snapshot")
    ledger = report_result(store, "service_snapshot_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "service_snapshot_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "service_snapshot_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_offered"] >= (record["offered"] or 0)
    assert profile["total_answered"] >= (record["answered"] or 0)
