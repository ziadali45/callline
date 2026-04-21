"""Audit depth tests for the finance group: exact ledgers and guarded moves."""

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

REPORTS = audit_reports("finance")
ENTITIES = group_entities("finance")
ACTIONS = [
    ("budget_audit_closed_guard", "budget", ["approved", "active"], "closed"),
    ("expense_claim_audit_paid_guard", "expense_claim", ["rejected"], "paid"),
    ("payroll_run_audit_paid_guard", "payroll_run", ["calculated", "approved"], "paid"),
    ("timesheet_audit_paid_guard", "timesheet", ["submitted", "approved"], "paid"),
    ("bonus_award_audit_rejected_guard", "bonus_award", ["approved", "paid"], "rejected"),
    ("referral_audit_rejected_guard", "referral", ["screening", "hired", "bonus_paid"], "rejected"),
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
