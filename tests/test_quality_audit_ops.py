"""Audit depth tests for the quality group: exact ledgers and guarded moves."""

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

REPORTS = audit_reports("quality")
ENTITIES = group_entities("quality")
ACTIONS = [
    ("qa_criterion_audit_retired_guard", "qa_criterion", ["active"], "retired"),
    (
        "qa_evaluation_audit_calibrated_guard",
        "qa_evaluation",
        ["submitted", "disputed"],
        "calibrated",
    ),
    ("coaching_session_audit_cancelled_guard", "coaching_session", ["missed"], "cancelled"),
    (
        "training_course_audit_archived_guard",
        "training_course",
        ["open", "running", "completed"],
        "archived",
    ),
    (
        "training_enrollment_audit_dropped_guard",
        "training_enrollment",
        ["attending", "passed", "failed"],
        "dropped",
    ),
    (
        "performance_review_audit_closed_guard",
        "performance_review",
        ["shared", "acknowledged"],
        "closed",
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
