"""Dependent rollups and second-edge guards for the finance group."""

from __future__ import annotations

import pytest

from harness import (
    assert_dependents_empty,
    assert_dependents_seeded,
    assert_ledger_exact,
    assert_second_edge,
)

REPORTS = [
    "expense_claim_parent_context_audit",
    "timesheet_parent_context_audit",
    "bonus_award_parent_context_audit",
    "referral_parent_context_audit",
]
ENTITIES = ["budget", "expense_claim", "payroll_run", "timesheet", "bonus_award", "referral"]
ACTIONS = [
    ("budget_audit_approved_guard", "budget", "draft", "approved"),
    ("expense_claim_audit_approved_guard", "expense_claim", "submitted", "approved"),
    ("payroll_run_audit_calculated_guard", "payroll_run", "draft", "calculated"),
    ("timesheet_audit_submitted_guard", "timesheet", "open", "submitted"),
    ("bonus_award_audit_approved_guard", "bonus_award", "nominated", "approved"),
    ("referral_audit_screening_guard", "referral", "submitted", "screening"),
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
