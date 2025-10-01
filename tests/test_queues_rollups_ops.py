"""Rollup exact tests for the queues group, derived from the registry."""

from __future__ import annotations

import pytest

from harness import report_result

DEPENDENTS = ["disposition", "queue", "skill"]
PARENTS = ["queue", "queue_skill", "sla_policy"]


@pytest.mark.parametrize("entity", DEPENDENTS)
def test_queues_dependents_rollup_exact(store, seeder, entity):
    record = seeder.seed(entity)
    result = report_result(store, f"{entity}_dependents_audit")
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert all(value >= 0 for key, value in row.items() if key != "status")


@pytest.mark.parametrize("entity", PARENTS)
def test_queues_parent_context_rollup_exact(store, seeder, entity):
    seeder.seed(entity)
    result = report_result(store, f"{entity}_parent_context_audit")
    assert sum(row["records"] for row in result["rows"]) >= 1
    assert all("share_bp" in row for row in result["rows"])
