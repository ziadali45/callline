"""Dependent rollups and second-edge guards for the queues group."""

from __future__ import annotations

import pytest

from harness import (
    assert_dependents_empty,
    assert_dependents_seeded,
    assert_ledger_exact,
    assert_second_edge,
)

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
    assert_dependents_empty(store, REPORTS)


def test_dependents_reports_seeded(store, seeder):
    assert_dependents_seeded(store, seeder, ENTITIES, REPORTS)


@pytest.mark.parametrize("name,entity,allowed,target", ACTIONS)
def test_second_edge_guarded_move(store, seeder, name, entity, allowed, target):
    assert_second_edge(store, seeder, name, entity, allowed, target)


@pytest.mark.parametrize("entity", ENTITIES)
def test_dependents_ledger_exact(store, seeder, entity):
    assert_ledger_exact(store, seeder, entity)
