"""Audit depth tests for the scheduling group: exact ledgers and guarded moves."""

from __future__ import annotations

import pytest

from harness import act, move_record, refused, report_result

REPORTS = [
    "shift_status_ledger_audit",
    "shift_numeric_profile_audit",
    "shift_starts_at_horizon_audit",
    "shift_reference_audit",
    "shift_swap_status_ledger_audit",
    "shift_swap_by_reason_audit",
    "shift_swap_reference_audit",
    "absence_status_ledger_audit",
    "absence_by_kind_audit",
    "absence_absence_date_horizon_audit",
    "absence_reference_audit",
    "leave_request_status_ledger_audit",
    "leave_request_by_kind_audit",
    "leave_request_numeric_profile_audit",
    "leave_request_starts_on_horizon_audit",
    "leave_request_reference_audit",
    "overtime_request_status_ledger_audit",
    "overtime_request_by_reason_audit",
    "overtime_request_numeric_profile_audit",
    "overtime_request_work_date_horizon_audit",
    "overtime_request_reference_audit",
    "holiday_status_ledger_audit",
    "holiday_by_name_audit",
    "holiday_holiday_date_horizon_audit",
    "holiday_reference_audit",
]
ENTITIES = ["shift", "shift_swap", "absence", "leave_request", "overtime_request", "holiday"]
ACTIONS = [
    ("shift_audit_cancelled_guard", "shift", ["missed"], "cancelled"),
    ("shift_swap_audit_rejected_guard", "shift_swap", ["approved"], "rejected"),
    ("absence_audit_closed_guard", "absence", ["verified"], "closed"),
    ("leave_request_audit_taken_guard", "leave_request", ["rejected"], "taken"),
    ("overtime_request_audit_worked_guard", "overtime_request", ["rejected"], "worked"),
    ("holiday_audit_observed_guard", "holiday", [], "observed"),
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
