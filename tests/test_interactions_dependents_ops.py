"""Dependent rollups and second-edge guards for the interactions group."""

from __future__ import annotations

import pytest

from harness import (
    assert_dependents_empty,
    assert_dependents_seeded,
    assert_ledger_exact,
    assert_second_edge,
)

REPORTS = [
    "call_dependents_audit",
    "call_parent_context_audit",
    "interaction_parent_context_audit",
    "callback_parent_context_audit",
    "ticket_dependents_audit",
    "ticket_parent_context_audit",
    "escalation_parent_context_audit",
    "survey_response_parent_context_audit",
]
ENTITIES = ["call", "interaction", "callback", "ticket", "escalation", "survey_response"]
ACTIONS = [
    ("call_audit_ringing_guard", "call", "queued", "ringing"),
    ("interaction_audit_pending_guard", "interaction", "open", "pending"),
    ("callback_audit_due_guard", "callback", "scheduled", "due"),
    ("ticket_audit_assigned_guard", "ticket", "open", "assigned"),
    ("escalation_audit_acknowledged_guard", "escalation", "raised", "acknowledged"),
    ("survey_response_audit_reviewed_guard", "survey_response", "received", "reviewed"),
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
