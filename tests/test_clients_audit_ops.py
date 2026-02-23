"""Audit depth tests for the clients group: exact ledgers and guarded moves."""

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

REPORTS = audit_reports("clients")
ENTITIES = group_entities("clients")
ACTIONS = [
    ("client_audit_active_guard", "client", ["active", "suspended"], "active"),
    ("contract_audit_ended_guard", "contract", ["active", "expiring"], "ended"),
    ("rate_card_audit_superseded_guard", "rate_card", ["active"], "superseded"),
    ("client_invoice_audit_void_guard", "client_invoice", ["issued", "paid"], "void"),
    ("invoice_line_audit_void_guard", "invoice_line", [], "void"),
    ("credit_note_audit_void_guard", "credit_note", ["issued", "applied"], "void"),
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
