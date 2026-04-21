"""Audit depth tests for the telephony group: exact ledgers and guarded moves."""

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

REPORTS = audit_reports("telephony")
ENTITIES = group_entities("telephony")
ACTIONS = [
    ("trunk_audit_active_guard", "trunk", ["active", "suspended"], "active"),
    ("extension_audit_available_guard", "extension", ["assigned"], "available"),
    ("ivr_flow_audit_retired_guard", "ivr_flow", ["testing", "live"], "retired"),
    ("ivr_node_audit_retired_guard", "ivr_node", [], "retired"),
    ("recording_audit_reviewed_guard", "recording", ["legal_hold"], "reviewed"),
    ("retention_policy_audit_superseded_guard", "retention_policy", ["active"], "superseded"),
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
