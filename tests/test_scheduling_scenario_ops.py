"""Scenario-exact audit tests for the scheduling group."""

from __future__ import annotations

from harness import report_result


def test_shift_scenario_exact(store, seeder):
    record = seeder.seed("shift")
    ledger = report_result(store, "shift_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "shift_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "shift_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_planned_break_minutes"] >= record["planned_break_minutes"]


def test_shift_swap_scenario_exact(store, seeder):
    record = seeder.seed("shift_swap")
    ledger = report_result(store, "shift_swap_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "shift_swap_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])


def test_absence_scenario_exact(store, seeder):
    record = seeder.seed("absence")
    ledger = report_result(store, "absence_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "absence_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])


def test_leave_request_scenario_exact(store, seeder):
    record = seeder.seed("leave_request")
    ledger = report_result(store, "leave_request_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "leave_request_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "leave_request_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_days"] >= record["days"]


def test_overtime_request_scenario_exact(store, seeder):
    record = seeder.seed("overtime_request")
    ledger = report_result(store, "overtime_request_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "overtime_request_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "overtime_request_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_hours"] >= record["hours"]
    assert profile["total_rate_multiplier_pct"] >= record["rate_multiplier_pct"]


def test_holiday_scenario_exact(store, seeder):
    record = seeder.seed("holiday")
    ledger = report_result(store, "holiday_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "holiday_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
