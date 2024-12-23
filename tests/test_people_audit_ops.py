"""Audit depth tests for the people group: exact ledgers and guarded moves."""

from __future__ import annotations

import pytest

from harness import act, move_record, refused, report_result

REPORTS = [
    "agent_status_ledger_audit",
    "agent_by_name_audit",
    "agent_hired_on_horizon_audit",
    "agent_reference_audit",
    "team_status_ledger_audit",
    "team_by_name_audit",
    "team_numeric_profile_audit",
    "team_reference_audit",
    "team_member_status_ledger_audit",
    "team_member_by_role_audit",
    "team_member_joined_on_horizon_audit",
    "team_member_reference_audit",
    "agent_skill_status_ledger_audit",
    "agent_skill_numeric_profile_audit",
    "agent_skill_certified_on_horizon_audit",
    "agent_skill_reference_audit",
    "shift_pattern_status_ledger_audit",
    "shift_pattern_by_name_audit",
    "shift_pattern_numeric_profile_audit",
    "roster_entry_status_ledger_audit",
    "roster_entry_work_date_horizon_audit",
    "roster_entry_reference_audit",
]
ENTITIES = ["agent", "team", "team_member", "agent_skill", "shift_pattern", "roster_entry"]
ACTIONS = [
    ("agent_audit_active_guard", "agent", ["training", "active", "on_leave"], "active"),
    ("team_audit_disbanded_guard", "team", ["active"], "disbanded"),
    ("team_member_audit_left_guard", "team_member", [], "left"),
    ("agent_skill_audit_revoked_guard", "agent_skill", ["expired"], "revoked"),
    ("shift_pattern_audit_retired_guard", "shift_pattern", ["active"], "retired"),
    (
        "roster_entry_audit_cancelled_guard",
        "roster_entry",
        ["published", "worked", "absent"],
        "cancelled",
    ),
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
