"""Audit depth tests for the interactions group: exact ledgers and guarded moves."""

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

REPORTS = audit_reports("interactions")
ENTITIES = group_entities("interactions")
ACTIONS = [
    ("call_audit_completed_guard", "call", ["ringing", "answered"], "completed"),
    ("interaction_audit_closed_guard", "interaction", ["pending", "resolved"], "closed"),
    ("callback_audit_cancelled_guard", "callback", ["due", "failed"], "cancelled"),
    (
        "ticket_audit_closed_guard",
        "ticket",
        ["assigned", "in_progress", "waiting", "resolved"],
        "closed",
    ),
    ("escalation_audit_resolved_guard", "escalation", ["acknowledged"], "resolved"),
    ("survey_response_audit_actioned_guard", "survey_response", ["reviewed"], "actioned"),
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
