"""Audit depth tests for the campaigns group: exact ledgers and guarded moves."""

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

REPORTS = audit_reports("campaigns")
ENTITIES = group_entities("campaigns")
ACTIONS = [
    ("campaign_audit_cancelled_guard", "campaign", ["active", "paused", "completed"], "cancelled"),
    (
        "campaign_list_audit_archived_guard",
        "campaign_list",
        ["ready", "in_use", "exhausted"],
        "archived",
    ),
    (
        "lead_audit_do_not_call_guard",
        "lead",
        ["queued", "contacted", "converted", "exhausted"],
        "do_not_call",
    ),
    ("lead_attempt_audit_verified_guard", "lead_attempt", [], "verified"),
    ("script_audit_retired_guard", "script", ["approved", "active"], "retired"),
    (
        "knowledge_article_audit_archived_guard",
        "knowledge_article",
        ["published", "review_due"],
        "archived",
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
