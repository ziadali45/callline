"""Exact-figure scenarios for clients insight reports and actions."""

import callline.actions_clients_insight
import callline.reports_clients_insight  # noqa: F401  (registers both)
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    refusals,
    report_result,
    row_tuples,
    status_of,
    walk_record,
)

REPORT_NAMES = [
    "client_industry_credit",
    "contract_seat_load_by_client",
    "rate_card_uplift_bands",
    "invoice_ageing_mix_by_client",
    "invoice_line_value_mix",
    "credit_note_load_by_client",
    "client_billing_depth",
    "client_country_exposure",
]
ACTION_NAMES = [
    "suspend_client_guard",
    "end_contract_guard",
    "supersede_rate_card_guard",
    "void_credit_note_guard",
]


def scenario(store, seeder):
    client = seeder.seed(
        "client", name="Acme", industry="retail", country="GB", credit_limit=500000
    )
    walk_record(store, "client", client, "active")
    contract = seeder.seed(
        "contract",
        client=client["id"],
        name="Acme core",
        monthly_fee=120000,
        seat_commitment=40,
        service_hours=100,
    )
    walk_record(store, "contract", contract, "active")
    card = seeder.seed(
        "rate_card",
        contract=contract["id"],
        name="Base",
        per_minute=20,
        per_ticket=500,
        after_hours_uplift=60,
    )
    walk_record(store, "rate_card", card, "active")
    invoice = seeder.seed(
        "client_invoice", contract=contract["id"], subtotal=40000, tax=8000, total=48000
    )
    walk_record(store, "client_invoice", invoice, "issued")
    seeder.seed(
        "invoice_line",
        invoice=invoice["id"],
        description="calls",
        quantity=2,
        unit_price=20000,
        amount=40000,
    )
    note = seeder.seed("credit_note", invoice=invoice["id"], amount=2000, reason="goodwill")
    walk_record(store, "credit_note", note, "issued")
    return client, contract, card, note


def test_registered_and_empty(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "clients")
    assert_reports_empty_quiet(store, REPORT_NAMES, "2026-02-15")


def test_reports_exact(store, seeder):
    scenario(store, seeder)
    assert row_tuples(
        report_result(store, "client_industry_credit"),
        "industry clients active prospects suspended credit_limit_cents max_credit_cents countries",
    ) == [("retail", 1, 1, 0, 0, 500000, 500000, 1)]
    assert row_tuples(
        report_result(store, "contract_seat_load_by_client"),
        "client contracts active expiring seats monthly_fee_cents service_hours fee_per_seat_x100",
    ) == [("Acme", 1, 1, 0, 40, 120000, 100, 300000)]
    assert row_tuples(
        report_result(store, "rate_card_uplift_bands"),
        "band rate_cards active per_minute_cents max_per_minute_cents per_ticket_cents",
    ) == [("over_50", 1, 1, 20, 20, 500)]
    assert row_tuples(
        report_result(store, "invoice_ageing_mix_by_client"),
        "client invoices issued overdue paid outstanding_cents total_cents",
    ) == [("Acme", 1, 1, 0, 0, 48000, 48000)]
    assert row_tuples(
        report_result(store, "invoice_line_value_mix"),
        "description lines quantity amount_cents max_unit_price_cents void_lines",
    ) == [("calls", 1, 2, 40000, 20000, 0)]
    assert row_tuples(
        report_result(store, "credit_note_load_by_client"),
        "client credit_notes issued applied amount_cents max_amount_cents",
    ) == [("Acme", 1, 1, 0, 2000, 2000)]
    assert row_tuples(
        report_result(store, "client_billing_depth"),
        "client contracts invoices invoiced_cents credit_limit_cents status",
    ) == [("Acme", 1, 1, 48000, 500000, "active")]
    assert row_tuples(
        report_result(store, "client_country_exposure"),
        "country clients active credit_limit_cents industries churned",
    ) == [("GB", 1, 1, 500000, 1, 0)]


def test_actions_exact_and_refusals(store, seeder):
    client, contract, card, note = scenario(store, seeder)
    refusals(
        store,
        "end_contract_guard",
        ("contract_open_invoices", {"contract": contract["code"], "reason": "term finished"}),
    )
    result = act(
        store, "void_credit_note_guard", credit_note=note["code"], reason="issued in error"
    )
    assert result["status"] == "void" and result["amount"] == 2000
    result = act(
        store, "supersede_rate_card_guard", rate_card=card["code"], reason="new pricing agreed"
    )
    assert result["status"] == "superseded"
    result = act(
        store, "suspend_client_guard", client=client["code"], reason="payment review pending"
    )
    assert result["status"] == "suspended"
    assert status_of(store, "client", client["code"]) == "suspended"
