"""Dependent rollups and second-edge guards for the finance group."""

from __future__ import annotations

import pytest

from harness import act, refused, report_result

REPORTS = [
    "expense_claim_parent_context_audit",
    "timesheet_parent_context_audit",
    "bonus_award_parent_context_audit",
    "referral_parent_context_audit",
]
ENTITIES = ["budget", "expense_claim", "payroll_run", "timesheet", "bonus_award", "referral"]
ACTIONS = [
    ("budget_audit_approved_guard", "budget", "draft", "approved"),
    ("expense_claim_audit_approved_guard", "expense_claim", "submitted", "approved"),
    ("payroll_run_audit_calculated_guard", "payroll_run", "draft", "calculated"),
    ("timesheet_audit_submitted_guard", "timesheet", "open", "submitted"),
    ("bonus_award_audit_approved_guard", "bonus_award", "nominated", "approved"),
    ("referral_audit_screening_guard", "referral", "submitted", "screening"),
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


def test_budget_dependents_exact(store, seeder):
    record = seeder.seed("budget")
    ledger = report_result(store, "budget_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_expense_claim_dependents_exact(store, seeder):
    record = seeder.seed("expense_claim")
    ledger = report_result(store, "expense_claim_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_payroll_run_dependents_exact(store, seeder):
    record = seeder.seed("payroll_run")
    ledger = report_result(store, "payroll_run_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_timesheet_dependents_exact(store, seeder):
    record = seeder.seed("timesheet")
    ledger = report_result(store, "timesheet_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_bonus_award_dependents_exact(store, seeder):
    record = seeder.seed("bonus_award")
    ledger = report_result(store, "bonus_award_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_referral_dependents_exact(store, seeder):
    record = seeder.seed("referral")
    ledger = report_result(store, "referral_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]
