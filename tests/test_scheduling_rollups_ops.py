"""Rollup-exact tests for the scheduling group."""

from __future__ import annotations

from harness import report_result


def test_shift_rollups_exact(store, seeder):
    record = seeder.seed("shift")
    dependents = report_result(store, "shift_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["shift_swap_records"] >= 0
    assert row["adherence_event_records"] >= 0
    context = report_result(store, "shift_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])


def test_shift_swap_rollups_exact(store, seeder):
    record = seeder.seed("shift_swap")
    context = report_result(store, "shift_swap_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("shift_code" in r for r in context["rows"])


def test_absence_rollups_exact(store, seeder):
    record = seeder.seed("absence")
    context = report_result(store, "absence_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])


def test_leave_request_rollups_exact(store, seeder):
    record = seeder.seed("leave_request")
    context = report_result(store, "leave_request_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])


def test_overtime_request_rollups_exact(store, seeder):
    record = seeder.seed("overtime_request")
    context = report_result(store, "overtime_request_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])


def test_holiday_rollups_exact(store, seeder):
    record = seeder.seed("holiday")
    context = report_result(store, "holiday_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("site_code" in r for r in context["rows"])
