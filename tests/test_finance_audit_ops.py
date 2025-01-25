"""Audit depth tests for the finance group: exact ledgers and guarded moves."""

from __future__ import annotations

import pytest

from harness import act, move_record, refused, report_result

REPORTS = [
    "budget_status_ledger_audit",
    "budget_by_name_audit",
    "budget_numeric_profile_audit",
    "budget_period_start_horizon_audit",
    "expense_claim_status_ledger_audit",
    "expense_claim_by_category_audit",
    "expense_claim_numeric_profile_audit",
    "expense_claim_incurred_on_horizon_audit",
    "expense_claim_reference_audit",
    "payroll_run_status_ledger_audit",
    "payroll_run_numeric_profile_audit",
    "payroll_run_period_start_horizon_audit",
    "timesheet_status_ledger_audit",
    "timesheet_numeric_profile_audit",
    "timesheet_period_start_horizon_audit",
    "timesheet_reference_audit",
    "bonus_award_status_ledger_audit",
    "bonus_award_by_reason_audit",
    "bonus_award_numeric_profile_audit",
    "bonus_award_awarded_on_horizon_audit",
    "bonus_award_reference_audit",
    "referral_status_ledger_audit",
    "referral_by_candidate_name_audit",
    "referral_numeric_profile_audit",
    "referral_reference_audit",
]
ENTITIES = ["budget", "expense_claim", "payroll_run", "timesheet", "bonus_award", "referral"]
ACTIONS = [
    ("budget_audit_closed_guard", "budget", ["approved", "active"], "closed"),
    ("expense_claim_audit_paid_guard", "expense_claim", ["rejected"], "paid"),
    ("payroll_run_audit_paid_guard", "payroll_run", ["calculated", "approved"], "paid"),
    ("timesheet_audit_paid_guard", "timesheet", ["submitted", "approved"], "paid"),
    ("bonus_award_audit_rejected_guard", "bonus_award", ["approved", "paid"], "rejected"),
    ("referral_audit_rejected_guard", "referral", ["screening", "hired", "bonus_paid"], "rejected"),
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
