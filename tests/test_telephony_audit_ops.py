"""Audit depth tests for the telephony group: exact ledgers and guarded moves."""

from __future__ import annotations

import pytest

from harness import act, move_record, refused, report_result

REPORTS = [
    "trunk_status_ledger_audit",
    "trunk_by_name_audit",
    "trunk_numeric_profile_audit",
    "trunk_reference_audit",
    "extension_status_ledger_audit",
    "extension_by_number_audit",
    "extension_reference_audit",
    "ivr_flow_status_ledger_audit",
    "ivr_flow_by_name_audit",
    "ivr_flow_numeric_profile_audit",
    "ivr_flow_reference_audit",
    "ivr_node_status_ledger_audit",
    "ivr_node_by_name_audit",
    "ivr_node_reference_audit",
    "recording_status_ledger_audit",
    "recording_by_storage_ref_audit",
    "recording_numeric_profile_audit",
    "recording_recorded_at_horizon_audit",
    "recording_reference_audit",
    "retention_policy_status_ledger_audit",
    "retention_policy_by_name_audit",
    "retention_policy_numeric_profile_audit",
]
ENTITIES = ["trunk", "extension", "ivr_flow", "ivr_node", "recording", "retention_policy"]
ACTIONS = [
    ("trunk_audit_active_guard", "trunk", ["active", "suspended"], "active"),
    ("extension_audit_available_guard", "extension", ["assigned"], "available"),
    ("ivr_flow_audit_retired_guard", "ivr_flow", ["testing", "live"], "retired"),
    ("ivr_node_audit_retired_guard", "ivr_node", [], "retired"),
    ("recording_audit_reviewed_guard", "recording", ["legal_hold"], "reviewed"),
    ("retention_policy_audit_superseded_guard", "retention_policy", ["active"], "superseded"),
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
