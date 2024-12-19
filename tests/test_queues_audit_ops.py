"""Audit depth tests for the queues group: exact ledgers and guarded moves."""

from __future__ import annotations

import pytest

from harness import act, move_record, refused, report_result

REPORTS = [
    "queue_status_ledger_audit",
    "queue_by_name_audit",
    "queue_numeric_profile_audit",
    "queue_reference_audit",
    "skill_status_ledger_audit",
    "skill_by_name_audit",
    "queue_skill_status_ledger_audit",
    "queue_skill_numeric_profile_audit",
    "queue_skill_reference_audit",
    "sla_policy_status_ledger_audit",
    "sla_policy_by_name_audit",
    "sla_policy_numeric_profile_audit",
    "sla_policy_reference_audit",
    "disposition_status_ledger_audit",
    "disposition_by_name_audit",
    "wrapup_code_status_ledger_audit",
    "wrapup_code_by_name_audit",
    "wrapup_code_numeric_profile_audit",
]
ENTITIES = ["queue", "skill", "queue_skill", "sla_policy", "disposition", "wrapup_code"]
ACTIONS = [
    ("queue_audit_active_guard", "queue", ["active", "paused"], "active"),
    ("skill_audit_retired_guard", "skill", ["active"], "retired"),
    ("queue_skill_audit_retired_guard", "queue_skill", [], "retired"),
    ("sla_policy_audit_superseded_guard", "sla_policy", ["active"], "superseded"),
    ("disposition_audit_retired_guard", "disposition", [], "retired"),
    ("wrapup_code_audit_retired_guard", "wrapup_code", [], "retired"),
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
