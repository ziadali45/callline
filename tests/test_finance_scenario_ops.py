"""Scenario-exact audit tests for the finance group."""

from __future__ import annotations

from harness import report_result


def test_budget_scenario_exact(store, seeder):
    record = seeder.seed("budget")
    ledger = report_result(store, "budget_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "budget_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "budget_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_amount"] >= (record["amount"] or 0)


def test_expense_claim_scenario_exact(store, seeder):
    record = seeder.seed("expense_claim")
    ledger = report_result(store, "expense_claim_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "expense_claim_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "expense_claim_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_amount"] >= (record["amount"] or 0)


def test_payroll_run_scenario_exact(store, seeder):
    record = seeder.seed("payroll_run")
    ledger = report_result(store, "payroll_run_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "payroll_run_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "payroll_run_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_gross_total"] >= (record["gross_total"] or 0)
    assert profile["total_headcount"] >= (record["headcount"] or 0)


def test_timesheet_scenario_exact(store, seeder):
    record = seeder.seed("timesheet")
    ledger = report_result(store, "timesheet_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "timesheet_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "timesheet_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_regular_hours"] >= (record["regular_hours"] or 0)
    assert profile["total_overtime_hours"] >= (record["overtime_hours"] or 0)


def test_bonus_award_scenario_exact(store, seeder):
    record = seeder.seed("bonus_award")
    ledger = report_result(store, "bonus_award_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "bonus_award_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "bonus_award_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_amount"] >= (record["amount"] or 0)


def test_referral_scenario_exact(store, seeder):
    record = seeder.seed("referral")
    ledger = report_result(store, "referral_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "referral_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "referral_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_bonus"] >= (record["bonus"] or 0)
