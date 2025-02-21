"""Dependent rollups and second-edge guards for the clients group."""

from __future__ import annotations

import pytest

from harness import act, refused, report_result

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
    for name in REPORTS:
        result = report_result(store, name)
        assert result["rows"] == [] and result["alerts"] == 0, name


def test_dependents_reports_seeded(store, seeder):
    for entity in ENTITIES:
        seeder.seed(entity)
    for name in REPORTS:
        result = report_result(store, name)
        assert result["row_count"] >= 1, name
        assert all("records" in row for row in result["rows"]), name
        assert sum(row["records"] for row in result["rows"]) >= 1, name


@pytest.mark.parametrize("name,entity,allowed,target", ACTIONS)
def test_second_edge_guarded_move(store, seeder, name, entity, allowed, target):
    record = seeder.seed(entity)
    assert record["status"] == allowed
    result = act(store, name, **{entity: record["code"], "reason": "dependent review done"})
    assert result["status"] == target and result[entity] == record["code"]
    refused(
        f"{entity}_not_{allowed}",
        act,
        store,
        name,
        **{entity: record["code"], "reason": "dependent review done"},
    )


def test_client_dependents_exact(store, seeder):
    record = seeder.seed("client")
    ledger = report_result(store, "client_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_contract_dependents_exact(store, seeder):
    record = seeder.seed("contract")
    ledger = report_result(store, "contract_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_rate_card_dependents_exact(store, seeder):
    record = seeder.seed("rate_card")
    ledger = report_result(store, "rate_card_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_client_invoice_dependents_exact(store, seeder):
    record = seeder.seed("client_invoice")
    ledger = report_result(store, "client_invoice_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_invoice_line_dependents_exact(store, seeder):
    record = seeder.seed("invoice_line")
    ledger = report_result(store, "invoice_line_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_credit_note_dependents_exact(store, seeder):
    record = seeder.seed("credit_note")
    ledger = report_result(store, "credit_note_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]
