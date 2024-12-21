"""Audit depth tests for the clients group: exact ledgers and guarded moves."""

from __future__ import annotations

import pytest

from harness import act, move_record, refused, report_result

REPORTS = [
    "client_status_ledger_audit",
    "client_by_name_audit",
    "client_numeric_profile_audit",
    "contract_status_ledger_audit",
    "contract_by_name_audit",
    "contract_numeric_profile_audit",
    "contract_starts_on_horizon_audit",
    "contract_reference_audit",
    "rate_card_status_ledger_audit",
    "rate_card_by_name_audit",
    "rate_card_numeric_profile_audit",
    "rate_card_effective_from_horizon_audit",
    "rate_card_reference_audit",
    "client_invoice_status_ledger_audit",
    "client_invoice_numeric_profile_audit",
    "client_invoice_period_start_horizon_audit",
    "client_invoice_reference_audit",
    "invoice_line_status_ledger_audit",
    "invoice_line_by_description_audit",
    "invoice_line_numeric_profile_audit",
    "invoice_line_reference_audit",
    "credit_note_status_ledger_audit",
    "credit_note_by_reason_audit",
    "credit_note_numeric_profile_audit",
    "credit_note_issued_on_horizon_audit",
    "credit_note_reference_audit",
]
ENTITIES = ["client", "contract", "rate_card", "client_invoice", "invoice_line", "credit_note"]
ACTIONS = [
    ("client_audit_active_guard", "client", ["active", "suspended"], "active"),
    ("contract_audit_ended_guard", "contract", ["active", "expiring"], "ended"),
    ("rate_card_audit_superseded_guard", "rate_card", ["active"], "superseded"),
    ("client_invoice_audit_void_guard", "client_invoice", ["issued", "paid"], "void"),
    ("invoice_line_audit_void_guard", "invoice_line", [], "void"),
    ("credit_note_audit_void_guard", "credit_note", ["issued", "applied"], "void"),
]


def test_audit_reports_empty_quiet(store):
    for name in REPORTS:
        params = {"as_of": "2026-01-15"} if "horizon" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name


def test_audit_status_ledgers_exact(store, seeder):
    for entity in ENTITIES:
        record = seeder.seed(entity)
        result = report_result(store, f"{entity}_status_ledger_audit")
        rows = [row for row in result["rows"] if row["status"] == record["status"]]
        assert rows and rows[0]["records"] >= 1, entity
        assert sum(row["share_bp"] for row in result["rows"]) >= 9990, entity
        assert rows[0]["codes"] == rows[0]["records"], entity


def test_audit_reports_seeded_rows(store, seeder):
    for entity in ENTITIES:
        seeder.seed(entity)
    for name in REPORTS:
        params = {"as_of": "2026-01-15"} if "horizon" in name else {}
        result = report_result(store, name, **params)
        assert result["row_count"] >= 1, name
        assert all("records" in row for row in result["rows"]), name


@pytest.mark.parametrize("name,entity,path,target", ACTIONS)
def test_audit_guarded_move(store, seeder, name, entity, path, target):
    record = seeder.seed(entity)
    for step in path:
        record = move_record(store, entity, record, step)
    result = act(store, name, **{entity: record["code"], "reason": "audit review complete"})
    assert result["status"] == target
    assert result[entity] == record["code"]


@pytest.mark.parametrize("name,entity,path,target", ACTIONS)
def test_audit_guarded_move_refusals(store, seeder, name, entity, path, target):
    record = seeder.seed(entity)
    refused(
        f"{entity}_reason_short",
        act,
        store,
        name,
        **{entity: record["code"], "reason": "short"},
    )
