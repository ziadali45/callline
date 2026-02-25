"""Audit depth tests for the workforce group: exact ledgers and guarded moves."""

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

REPORTS = audit_reports("workforce")
ENTITIES = group_entities("workforce")
ACTIONS = [
    ("forecast_audit_superseded_guard", "forecast", ["published"], "superseded"),
    (
        "staffing_plan_audit_superseded_guard",
        "staffing_plan",
        ["approved", "executed"],
        "superseded",
    ),
    ("adherence_event_audit_confirmed_guard", "adherence_event", ["excused"], "confirmed"),
    ("aux_code_audit_retired_guard", "aux_code", [], "retired"),
    ("break_entry_audit_flagged_guard", "break_entry", ["closed"], "flagged"),
    ("service_snapshot_audit_reviewed_guard", "service_snapshot", [], "reviewed"),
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
