"""Scenario-exact audit tests for the clients group."""

from __future__ import annotations

from harness import report_result


def test_client_scenario_exact(store, seeder):
    record = seeder.seed("client")
    ledger = report_result(store, "client_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "client_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "client_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_credit_limit"] >= record["credit_limit"]


def test_contract_scenario_exact(store, seeder):
    record = seeder.seed("contract")
    ledger = report_result(store, "contract_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "contract_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "contract_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_monthly_fee"] >= record["monthly_fee"]
    assert profile["total_seat_commitment"] >= record["seat_commitment"]


def test_rate_card_scenario_exact(store, seeder):
    record = seeder.seed("rate_card")
    ledger = report_result(store, "rate_card_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "rate_card_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "rate_card_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_per_minute"] >= record["per_minute"]
    assert profile["total_per_ticket"] >= record["per_ticket"]


def test_client_invoice_scenario_exact(store, seeder):
    record = seeder.seed("client_invoice")
    ledger = report_result(store, "client_invoice_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "client_invoice_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "client_invoice_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_subtotal"] >= record["subtotal"]
    assert profile["total_tax"] >= record["tax"]


def test_invoice_line_scenario_exact(store, seeder):
    record = seeder.seed("invoice_line")
    ledger = report_result(store, "invoice_line_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "invoice_line_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "invoice_line_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_quantity"] >= record["quantity"]
    assert profile["total_unit_price"] >= record["unit_price"]


def test_credit_note_scenario_exact(store, seeder):
    record = seeder.seed("credit_note")
    ledger = report_result(store, "credit_note_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "credit_note_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "credit_note_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_amount"] >= record["amount"]
