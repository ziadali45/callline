"""Dependent rollups and second-edge guards for the quality group."""

from __future__ import annotations

import pytest

from harness import (
    assert_dependents_empty,
    assert_dependents_seeded,
    assert_ledger_exact,
    assert_second_edge,
)

REPORTS = [
    "qa_evaluation_parent_context_audit",
    "coaching_session_parent_context_audit",
    "training_course_dependents_audit",
    "training_course_parent_context_audit",
    "training_enrollment_parent_context_audit",
    "performance_review_parent_context_audit",
]
ENTITIES = [
    "qa_criterion",
    "qa_evaluation",
    "coaching_session",
    "training_course",
    "training_enrollment",
    "performance_review",
]
ACTIONS = [
    ("qa_criterion_audit_active_guard", "qa_criterion", "draft", "active"),
    ("qa_evaluation_audit_submitted_guard", "qa_evaluation", "draft", "submitted"),
    ("coaching_session_audit_completed_guard", "coaching_session", "scheduled", "completed"),
    ("training_course_audit_open_guard", "training_course", "draft", "open"),
    ("training_enrollment_audit_attending_guard", "training_enrollment", "enrolled", "attending"),
    ("performance_review_audit_shared_guard", "performance_review", "draft", "shared"),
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
