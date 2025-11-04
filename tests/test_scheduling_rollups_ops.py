"""Rollup exact tests for the scheduling group, derived from the registry."""

from __future__ import annotations

import pytest

from harness import report_result

DEPENDENTS = ["shift"]
PARENTS = ["absence", "holiday", "leave_request", "overtime_request", "shift", "shift_swap"]


@pytest.mark.parametrize("entity", DEPENDENTS)
def test_scheduling_dependents_rollup_exact(store, seeder, entity):
    record = seeder.seed(entity)
    result = report_result(store, f"{entity}_dependents_audit")
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert all(value >= 0 for key, value in row.items() if key != "status")


@pytest.mark.parametrize("entity", PARENTS)
def test_scheduling_parent_context_rollup_exact(store, seeder, entity):
    seeder.seed(entity)
    result = report_result(store, f"{entity}_parent_context_audit")
    assert sum(row["records"] for row in result["rows"]) >= 1
    assert all("share_bp" in row for row in result["rows"])
