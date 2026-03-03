"""Dependent rollups and second-edge guards for the scheduling group."""

from __future__ import annotations

import pytest

from harness import (
    assert_dependents_empty,
    assert_dependents_seeded,
    assert_ledger_exact,
    assert_second_edge,
)

REPORTS = [
    "shift_dependents_audit",
    "shift_parent_context_audit",
    "shift_swap_parent_context_audit",
    "absence_parent_context_audit",
    "leave_request_parent_context_audit",
    "overtime_request_parent_context_audit",
    "holiday_parent_context_audit",
]
ENTITIES = ["shift", "shift_swap", "absence", "leave_request", "overtime_request", "holiday"]
ACTIONS = [
    ("shift_audit_in_progress_guard", "shift", "scheduled", "in_progress"),
    ("shift_swap_audit_approved_guard", "shift_swap", "requested", "approved"),
    ("absence_audit_verified_guard", "absence", "reported", "verified"),
    ("leave_request_audit_approved_guard", "leave_request", "requested", "approved"),
    ("overtime_request_audit_approved_guard", "overtime_request", "requested", "approved"),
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
