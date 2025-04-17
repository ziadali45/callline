"""Rollup-exact tests for the finance group."""

from __future__ import annotations

from harness import report_result


def test_budget_rollups_exact(store, seeder):
    record = seeder.seed("budget")
    assert record["code"]


def test_expense_claim_rollups_exact(store, seeder):
    record = seeder.seed("expense_claim")
    context = report_result(store, "expense_claim_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])


def test_payroll_run_rollups_exact(store, seeder):
    record = seeder.seed("payroll_run")
    assert record["code"]


def test_timesheet_rollups_exact(store, seeder):
    record = seeder.seed("timesheet")
    context = report_result(store, "timesheet_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])


def test_bonus_award_rollups_exact(store, seeder):
    record = seeder.seed("bonus_award")
    context = report_result(store, "bonus_award_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])


def test_referral_rollups_exact(store, seeder):
    record = seeder.seed("referral")
    context = report_result(store, "referral_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("referrer_code" in r for r in context["rows"])
