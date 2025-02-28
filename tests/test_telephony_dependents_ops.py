"""Dependent rollups and second-edge guards for the telephony group."""

from __future__ import annotations

import pytest

from harness import act, refused, report_result

REPORTS = [
    "trunk_parent_context_audit",
    "extension_parent_context_audit",
    "ivr_flow_dependents_audit",
    "ivr_flow_parent_context_audit",
    "ivr_node_parent_context_audit",
    "recording_parent_context_audit",
]
ENTITIES = ["trunk", "extension", "ivr_flow", "ivr_node", "recording", "retention_policy"]
ACTIONS = [
    ("extension_audit_assigned_guard", "extension", "available", "assigned"),
    ("ivr_flow_audit_testing_guard", "ivr_flow", "draft", "testing"),
    ("retention_policy_audit_active_guard", "retention_policy", "draft", "active"),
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


def test_trunk_dependents_exact(store, seeder):
    record = seeder.seed("trunk")
    ledger = report_result(store, "trunk_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_extension_dependents_exact(store, seeder):
    record = seeder.seed("extension")
    ledger = report_result(store, "extension_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_ivr_flow_dependents_exact(store, seeder):
    record = seeder.seed("ivr_flow")
    ledger = report_result(store, "ivr_flow_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_ivr_node_dependents_exact(store, seeder):
    record = seeder.seed("ivr_node")
    ledger = report_result(store, "ivr_node_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_recording_dependents_exact(store, seeder):
    record = seeder.seed("recording")
    ledger = report_result(store, "recording_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_retention_policy_dependents_exact(store, seeder):
    record = seeder.seed("retention_policy")
    ledger = report_result(store, "retention_policy_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]
