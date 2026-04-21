"""Dependent rollups and second-edge guards for the campaigns group."""

from __future__ import annotations

import pytest

from harness import (
    assert_dependents_empty,
    assert_dependents_seeded,
    assert_ledger_exact,
    assert_second_edge,
)

REPORTS = [
    "campaign_dependents_audit",
    "campaign_parent_context_audit",
    "campaign_list_dependents_audit",
    "campaign_list_parent_context_audit",
    "lead_dependents_audit",
    "lead_parent_context_audit",
    "lead_attempt_parent_context_audit",
    "script_parent_context_audit",
]
ENTITIES = ["campaign", "campaign_list", "lead", "lead_attempt", "script", "knowledge_article"]
ACTIONS = [
    ("campaign_audit_active_guard", "campaign", "draft", "active"),
    ("campaign_list_audit_ready_guard", "campaign_list", "loading", "ready"),
    ("lead_audit_queued_guard", "lead", "new", "queued"),
    ("script_audit_approved_guard", "script", "draft", "approved"),
    ("knowledge_article_audit_published_guard", "knowledge_article", "draft", "published"),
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
