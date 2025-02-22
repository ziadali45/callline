"""Dependent rollups and second-edge guards for the people group."""

from __future__ import annotations

import pytest

from harness import act, refused, report_result

REPORTS = [
    "agent_dependents_audit",
    "agent_parent_context_audit",
    "team_dependents_audit",
    "team_parent_context_audit",
    "team_member_parent_context_audit",
    "agent_skill_parent_context_audit",
    "shift_pattern_dependents_audit",
    "roster_entry_parent_context_audit",
]
ENTITIES = ["agent", "team", "team_member", "agent_skill", "shift_pattern", "roster_entry"]
ACTIONS = [
    ("agent_audit_training_guard", "agent", "applicant", "training"),
    ("team_audit_active_guard", "team", "forming", "active"),
    ("agent_skill_audit_expired_guard", "agent_skill", "active", "expired"),
    ("shift_pattern_audit_active_guard", "shift_pattern", "draft", "active"),
    ("roster_entry_audit_published_guard", "roster_entry", "planned", "published"),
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


def test_agent_dependents_exact(store, seeder):
    record = seeder.seed("agent")
    ledger = report_result(store, "agent_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_team_dependents_exact(store, seeder):
    record = seeder.seed("team")
    ledger = report_result(store, "team_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_team_member_dependents_exact(store, seeder):
    record = seeder.seed("team_member")
    ledger = report_result(store, "team_member_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_agent_skill_dependents_exact(store, seeder):
    record = seeder.seed("agent_skill")
    ledger = report_result(store, "agent_skill_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_shift_pattern_dependents_exact(store, seeder):
    record = seeder.seed("shift_pattern")
    ledger = report_result(store, "shift_pattern_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_roster_entry_dependents_exact(store, seeder):
    record = seeder.seed("roster_entry")
    ledger = report_result(store, "roster_entry_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]
