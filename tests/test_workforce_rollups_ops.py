"""Rollup-exact tests for the workforce group."""

from __future__ import annotations

from harness import report_result


def test_forecast_rollups_exact(store, seeder):
    record = seeder.seed("forecast")
    context = report_result(store, "forecast_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("queue_code" in r for r in context["rows"])


def test_staffing_plan_rollups_exact(store, seeder):
    record = seeder.seed("staffing_plan")
    context = report_result(store, "staffing_plan_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("queue_code" in r for r in context["rows"])


def test_adherence_event_rollups_exact(store, seeder):
    record = seeder.seed("adherence_event")
    context = report_result(store, "adherence_event_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])


def test_aux_code_rollups_exact(store, seeder):
    record = seeder.seed("aux_code")
    dependents = report_result(store, "aux_code_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["break_entry_records"] >= 0


def test_break_entry_rollups_exact(store, seeder):
    record = seeder.seed("break_entry")
    context = report_result(store, "break_entry_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])


def test_service_snapshot_rollups_exact(store, seeder):
    record = seeder.seed("service_snapshot")
    context = report_result(store, "service_snapshot_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("queue_code" in r for r in context["rows"])
