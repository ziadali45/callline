"""Dependent rollups and second-edge guards for the scheduling group."""

from __future__ import annotations

import pytest

from harness import act, refused, report_result

REPORTS = [
    "shift_dependents_audit",
    "shift_parent_context_audit",
    "shift_swap_parent_context_audit",
    "absence_parent_context_audit",
    "leave_request_parent_context_audit",
    "overtime_request_parent_context_audit",
    "holiday_parent_context_audit",
]
ENTITIES = ["shift", "shift_swap", "absence", "leave_request", "overtime_request", "holiday"]
ACTIONS = [
    ("shift_audit_in_progress_guard", "shift", "scheduled", "in_progress"),
    ("shift_swap_audit_approved_guard", "shift_swap", "requested", "approved"),
    ("absence_audit_verified_guard", "absence", "reported", "verified"),
    ("leave_request_audit_approved_guard", "leave_request", "requested", "approved"),
    ("overtime_request_audit_approved_guard", "overtime_request", "requested", "approved"),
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


def test_shift_dependents_exact(store, seeder):
    record = seeder.seed("shift")
    ledger = report_result(store, "shift_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_shift_swap_dependents_exact(store, seeder):
    record = seeder.seed("shift_swap")
    ledger = report_result(store, "shift_swap_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_absence_dependents_exact(store, seeder):
    record = seeder.seed("absence")
    ledger = report_result(store, "absence_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_leave_request_dependents_exact(store, seeder):
    record = seeder.seed("leave_request")
    ledger = report_result(store, "leave_request_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_overtime_request_dependents_exact(store, seeder):
    record = seeder.seed("overtime_request")
    ledger = report_result(store, "overtime_request_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_holiday_dependents_exact(store, seeder):
    record = seeder.seed("holiday")
    ledger = report_result(store, "holiday_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]
