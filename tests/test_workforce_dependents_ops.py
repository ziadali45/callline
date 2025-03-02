"""Dependent rollups and second-edge guards for the workforce group."""

from __future__ import annotations

import pytest

from harness import act, refused, report_result

REPORTS = [
    "forecast_parent_context_audit",
    "staffing_plan_parent_context_audit",
    "adherence_event_parent_context_audit",
    "aux_code_dependents_audit",
    "break_entry_parent_context_audit",
    "service_snapshot_parent_context_audit",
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
    ("forecast_audit_published_guard", "forecast", "draft", "published"),
    ("staffing_plan_audit_approved_guard", "staffing_plan", "draft", "approved"),
    ("adherence_event_audit_excused_guard", "adherence_event", "recorded", "excused"),
    ("break_entry_audit_closed_guard", "break_entry", "open", "closed"),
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


def test_forecast_dependents_exact(store, seeder):
    record = seeder.seed("forecast")
    ledger = report_result(store, "forecast_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_staffing_plan_dependents_exact(store, seeder):
    record = seeder.seed("staffing_plan")
    ledger = report_result(store, "staffing_plan_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_adherence_event_dependents_exact(store, seeder):
    record = seeder.seed("adherence_event")
    ledger = report_result(store, "adherence_event_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_aux_code_dependents_exact(store, seeder):
    record = seeder.seed("aux_code")
    ledger = report_result(store, "aux_code_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_break_entry_dependents_exact(store, seeder):
    record = seeder.seed("break_entry")
    ledger = report_result(store, "break_entry_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_service_snapshot_dependents_exact(store, seeder):
    record = seeder.seed("service_snapshot")
    ledger = report_result(store, "service_snapshot_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]
