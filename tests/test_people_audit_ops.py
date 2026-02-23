"""Audit depth tests for the people group: exact ledgers and guarded moves."""

from __future__ import annotations

import pytest

from harness import (
    assert_audit_empty,
    assert_audit_ledgers,
    assert_audit_seeded,
    assert_guarded_move,
    assert_guarded_refusal,
    audit_reports,
    group_entities,
)

REPORTS = audit_reports("people")
ENTITIES = group_entities("people")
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
    assert_audit_empty(store, REPORTS)


def test_audit_status_ledgers_exact(store, seeder):
    assert_audit_ledgers(store, seeder, ENTITIES)


def test_audit_reports_seeded_rows(store, seeder):
    assert_audit_seeded(store, seeder, ENTITIES, REPORTS)


@pytest.mark.parametrize("name,entity,path,target", ACTIONS)
def test_audit_guarded_move(store, seeder, name, entity, path, target):
    assert_guarded_move(store, seeder, name, entity, path, target)


@pytest.mark.parametrize("name,entity,path,target", ACTIONS)
def test_audit_guarded_move_refusals(store, seeder, name, entity, path, target):
    assert_guarded_refusal(store, seeder, name, entity)
