"""Audit depth tests for the workforce group: exact ledgers and guarded moves."""

from __future__ import annotations

import pytest

from harness import act, move_record, refused, report_result

REPORTS = [
    "forecast_status_ledger_audit",
    "forecast_by_interval_start_audit",
    "forecast_numeric_profile_audit",
    "forecast_forecast_date_horizon_audit",
    "forecast_reference_audit",
    "staffing_plan_status_ledger_audit",
    "staffing_plan_numeric_profile_audit",
    "staffing_plan_plan_date_horizon_audit",
    "staffing_plan_reference_audit",
    "adherence_event_status_ledger_audit",
    "adherence_event_by_kind_audit",
    "adherence_event_numeric_profile_audit",
    "adherence_event_occurred_at_horizon_audit",
    "adherence_event_reference_audit",
    "aux_code_status_ledger_audit",
    "aux_code_by_name_audit",
    "aux_code_numeric_profile_audit",
    "break_entry_status_ledger_audit",
    "break_entry_numeric_profile_audit",
    "break_entry_started_at_horizon_audit",
    "break_entry_reference_audit",
    "service_snapshot_status_ledger_audit",
    "service_snapshot_numeric_profile_audit",
    "service_snapshot_captured_at_horizon_audit",
    "service_snapshot_reference_audit",
]
ENTITIES = [
    "forecast",
    "staffing_plan",
    "adherence_event",
    "aux_code",
    "break_entry",
    "service_snapshot",
]
ACTIONS = [
    ("forecast_audit_superseded_guard", "forecast", ["published"], "superseded"),
    (
        "staffing_plan_audit_superseded_guard",
        "staffing_plan",
        ["approved", "executed"],
        "superseded",
    ),
    ("adherence_event_audit_confirmed_guard", "adherence_event", ["excused"], "confirmed"),
    ("aux_code_audit_retired_guard", "aux_code", [], "retired"),
    ("break_entry_audit_flagged_guard", "break_entry", ["closed"], "flagged"),
    ("service_snapshot_audit_reviewed_guard", "service_snapshot", [], "reviewed"),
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
