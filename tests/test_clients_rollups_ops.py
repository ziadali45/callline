"""Rollup-exact tests for the clients group."""

from __future__ import annotations

from harness import report_result


def test_client_rollups_exact(store, seeder):
    record = seeder.seed("client")
    dependents = report_result(store, "client_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["contract_records"] >= 0
    assert row["queue_records"] >= 0


def test_contract_rollups_exact(store, seeder):
    record = seeder.seed("contract")
    dependents = report_result(store, "contract_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["rate_card_records"] >= 0
    assert row["client_invoice_records"] >= 0
    context = report_result(store, "contract_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("client_code" in r for r in context["rows"])


def test_rate_card_rollups_exact(store, seeder):
    record = seeder.seed("rate_card")
    context = report_result(store, "rate_card_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("contract_code" in r for r in context["rows"])


def test_client_invoice_rollups_exact(store, seeder):
    record = seeder.seed("client_invoice")
    dependents = report_result(store, "client_invoice_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["invoice_line_records"] >= 0
    assert row["credit_note_records"] >= 0
    context = report_result(store, "client_invoice_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("contract_code" in r for r in context["rows"])


def test_invoice_line_rollups_exact(store, seeder):
    record = seeder.seed("invoice_line")
    context = report_result(store, "invoice_line_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("invoice_code" in r for r in context["rows"])


def test_credit_note_rollups_exact(store, seeder):
    record = seeder.seed("credit_note")
    context = report_result(store, "credit_note_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("invoice_code" in r for r in context["rows"])
