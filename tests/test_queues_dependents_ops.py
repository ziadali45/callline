"""Dependent rollups and second-edge guards for the queues group."""

from __future__ import annotations

import pytest

from harness import act, refused, report_result

REPORTS = [
    "queue_dependents_audit",
    "queue_parent_context_audit",
    "skill_dependents_audit",
    "queue_skill_parent_context_audit",
    "sla_policy_parent_context_audit",
    "disposition_dependents_audit",
]
ENTITIES = ["queue", "skill", "queue_skill", "sla_policy", "disposition", "wrapup_code"]
ACTIONS = [
    ("skill_audit_active_guard", "skill", "draft", "active"),
    ("sla_policy_audit_active_guard", "sla_policy", "draft", "active"),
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


def test_queue_dependents_exact(store, seeder):
    record = seeder.seed("queue")
    ledger = report_result(store, "queue_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_skill_dependents_exact(store, seeder):
    record = seeder.seed("skill")
    ledger = report_result(store, "skill_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_queue_skill_dependents_exact(store, seeder):
    record = seeder.seed("queue_skill")
    ledger = report_result(store, "queue_skill_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_sla_policy_dependents_exact(store, seeder):
    record = seeder.seed("sla_policy")
    ledger = report_result(store, "sla_policy_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_disposition_dependents_exact(store, seeder):
    record = seeder.seed("disposition")
    ledger = report_result(store, "disposition_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_wrapup_code_dependents_exact(store, seeder):
    record = seeder.seed("wrapup_code")
    ledger = report_result(store, "wrapup_code_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]
