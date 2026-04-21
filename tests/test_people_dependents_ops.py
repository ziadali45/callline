"""Dependent rollups and second-edge guards for the people group."""

from __future__ import annotations

import pytest

from harness import (
    assert_dependents_empty,
    assert_dependents_seeded,
    assert_ledger_exact,
    assert_second_edge,
)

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
    assert_dependents_empty(store, REPORTS)


def test_dependents_reports_seeded(store, seeder):
    assert_dependents_seeded(store, seeder, ENTITIES, REPORTS)


@pytest.mark.parametrize("name,entity,allowed,target", ACTIONS)
def test_second_edge_guarded_move(store, seeder, name, entity, allowed, target):
    assert_second_edge(store, seeder, name, entity, allowed, target)


@pytest.mark.parametrize("entity", ENTITIES)
def test_dependents_ledger_exact(store, seeder, entity):
    assert_ledger_exact(store, seeder, entity)
