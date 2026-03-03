"""Dependent rollups and second-edge guards for the clients group."""

from __future__ import annotations

import pytest

from harness import (
    assert_dependents_empty,
    assert_dependents_seeded,
    assert_ledger_exact,
    assert_second_edge,
)

REPORTS = [
    "client_dependents_audit",
    "contract_dependents_audit",
    "contract_parent_context_audit",
    "rate_card_parent_context_audit",
    "client_invoice_dependents_audit",
    "client_invoice_parent_context_audit",
    "invoice_line_parent_context_audit",
    "credit_note_parent_context_audit",
]
ENTITIES = ["client", "contract", "rate_card", "client_invoice", "invoice_line", "credit_note"]
ACTIONS = [
    ("contract_audit_active_guard", "contract", "draft", "active"),
    ("rate_card_audit_active_guard", "rate_card", "draft", "active"),
    ("client_invoice_audit_issued_guard", "client_invoice", "draft", "issued"),
    ("credit_note_audit_issued_guard", "credit_note", "draft", "issued"),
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
