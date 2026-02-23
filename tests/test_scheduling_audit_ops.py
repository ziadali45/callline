"""Audit depth tests for the scheduling group: exact ledgers and guarded moves."""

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

REPORTS = audit_reports("scheduling")
ENTITIES = group_entities("scheduling")
ACTIONS = [
    ("shift_audit_cancelled_guard", "shift", ["missed"], "cancelled"),
    ("shift_swap_audit_rejected_guard", "shift_swap", ["approved"], "rejected"),
    ("absence_audit_closed_guard", "absence", ["verified"], "closed"),
    ("leave_request_audit_taken_guard", "leave_request", ["rejected"], "taken"),
    ("overtime_request_audit_worked_guard", "overtime_request", ["rejected"], "worked"),
    ("holiday_audit_observed_guard", "holiday", [], "observed"),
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
