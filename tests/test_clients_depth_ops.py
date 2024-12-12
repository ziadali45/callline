"""Exact-figure scenarios for clients depth reports."""

import callline.reports_clients_depth  # noqa: F401
from harness import assert_reports_empty_quiet, report_result, walk_record

REPORT_NAMES = [
    "manager_client_load",
    "contract_term_load",
    "rate_card_contract_load",
    "invoice_period_load",
    "line_invoice_load",
    "credit_note_invoice_load",
    "client_contract_view",
    "industry_invoice_depth",
]


def test_empty_quiet(store):
    assert_reports_empty_quiet(store, REPORT_NAMES, "2026-02-15")


def test_reports_exact(store, seeder):
    client = seeder.seed("client", name="Acme", industry="retail", account_manager="ops.lead")
    contract = seeder.seed(
        "contract", client=client["id"], name="Core", monthly_fee=100000, seat_commitment=20
    )
    walk_record(store, "contract", contract, "active")
    card = seeder.seed("rate_card", contract=contract["id"], name="Base", per_minute=20)
    walk_record(store, "rate_card", card, "active")
    invoice = seeder.seed(
        "client_invoice",
        contract=contract["id"],
        subtotal=40000,
        tax=8000,
        total=48000,
        period_start="2026-01-01",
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
    seeder.seed("credit_note", invoice=invoice["id"], amount=2000)
    for name in REPORT_NAMES:
        assert report_result(store, name)["rows"], name
    assert report_result(store, "manager_client_load")["rows"][0]["manager"] == "ops.lead"
    assert report_result(store, "industry_invoice_depth")["rows"][0]["total_cents"] == 48000
