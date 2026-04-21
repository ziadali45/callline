"""Audit depth tests for the queues group: exact ledgers and guarded moves."""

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

REPORTS = audit_reports("queues")
ENTITIES = group_entities("queues")
ACTIONS = [
    ("queue_audit_active_guard", "queue", ["active", "paused"], "active"),
    ("skill_audit_retired_guard", "skill", ["active"], "retired"),
    ("queue_skill_audit_retired_guard", "queue_skill", [], "retired"),
    ("sla_policy_audit_superseded_guard", "sla_policy", ["active"], "superseded"),
    ("disposition_audit_retired_guard", "disposition", [], "retired"),
    ("wrapup_code_audit_retired_guard", "wrapup_code", [], "retired"),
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
