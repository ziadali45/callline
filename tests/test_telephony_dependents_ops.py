"""Dependent rollups and second-edge guards for the telephony group."""

from __future__ import annotations

import pytest

from harness import (
    assert_dependents_empty,
    assert_dependents_seeded,
    assert_ledger_exact,
    assert_second_edge,
)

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
    assert_dependents_empty(store, REPORTS)


def test_dependents_reports_seeded(store, seeder):
    assert_dependents_seeded(store, seeder, ENTITIES, REPORTS)


@pytest.mark.parametrize("name,entity,allowed,target", ACTIONS)
def test_second_edge_guarded_move(store, seeder, name, entity, allowed, target):
    assert_second_edge(store, seeder, name, entity, allowed, target)


@pytest.mark.parametrize("entity", ENTITIES)
def test_dependents_ledger_exact(store, seeder, entity):
    assert_ledger_exact(store, seeder, entity)
