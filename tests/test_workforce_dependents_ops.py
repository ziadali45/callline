"""Dependent rollups and second-edge guards for the workforce group."""

from __future__ import annotations

import pytest

from harness import (
    assert_dependents_empty,
    assert_dependents_seeded,
    assert_ledger_exact,
    assert_second_edge,
)

REPORTS = [
    "forecast_parent_context_audit",
    "staffing_plan_parent_context_audit",
    "adherence_event_parent_context_audit",
    "aux_code_dependents_audit",
    "break_entry_parent_context_audit",
    "service_snapshot_parent_context_audit",
]
ENTITIES = [
    "forecast",
    "staffing_plan",
    "adherence_event",
    "aux_code",
    "break_entry",
    "service_snapshot",
]
ACTIONS = [
    ("forecast_audit_published_guard", "forecast", "draft", "published"),
    ("staffing_plan_audit_approved_guard", "staffing_plan", "draft", "approved"),
    ("adherence_event_audit_excused_guard", "adherence_event", "recorded", "excused"),
    ("break_entry_audit_closed_guard", "break_entry", "open", "closed"),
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
