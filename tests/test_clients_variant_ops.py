"""Variant scenario exact tests for the clients group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_clients_review_ops import seed_clients_review


def seed_clients_variant(seeder, store):
    seed_clients_review(seeder, store)

    delta = seeder.seed(
        "client",
        name="Delta Health",
        industry="healthcare",
        account_manager="mgr-b",
        credit_limit=80000,
        country="IE",
    )
    epsilon = seeder.seed(
        "client",
        name="Epsilon Retail",
        industry="retail",
        account_manager="mgr-b",
        credit_limit=40000,
        country="UK",
    )
    for client in (delta, epsilon):
        move_record(store, "client", client, "active")
    contract = seeder.seed(
        "contract",
        client=delta["id"],
        name="Delta Core",
        starts_on="2026-01-01",
        ends_on="2026-09-30",
        monthly_fee=64000,
        seat_commitment=16,
        service_hours=168,
    )
    contract2 = seeder.seed(
        "contract",
        client=epsilon["id"],
        name="Epsilon Pilot",
        starts_on="2026-02-01",
        ends_on="2026-05-31",
        monthly_fee=18000,
        seat_commitment=4,
        service_hours=40,
    )
    move_record(store, "contract", contract, "active")
    move_record(store, "contract", contract2, "active")
    move_record(store, "contract", contract2, "expiring")
    invoice = seeder.seed(
        "client_invoice",
        contract=contract["id"],
        period_start="2026-01-01",
        period_end="2026-01-31",
        subtotal=64000,
        tax=12800,
        total=76800,
        due_on="2026-02-15",
    )
    invoice2 = seeder.seed(
        "client_invoice",
        contract=contract["id"],
        period_start="2025-12-01",
        period_end="2025-12-31",
        subtotal=64000,
        tax=12800,
        total=76800,
        due_on="2026-01-05",
    )
    invoice3 = seeder.seed(
        "client_invoice",
        contract=contract2["id"],
        period_start="2026-01-01",
        period_end="2026-01-31",
        subtotal=18000,
        tax=3600,
        total=21600,
        due_on="2026-01-25",
    )
    move_record(store, "client_invoice", invoice, "issued")
    move_record(store, "client_invoice", invoice2, "issued")
    move_record(store, "client_invoice", invoice2, "overdue")
    move_record(store, "client_invoice", invoice3, "issued")
    move_record(store, "client_invoice", invoice3, "paid")
    for description, quantity, unit_price in (
        ("Seat fees", 16, 3500),
        ("Usage", 1, 8000),
        ("Setup", 2, 2500),
    ):
        seeder.seed(
            "invoice_line",
            invoice=invoice["id"],
            description=description,
            quantity=quantity,
            unit_price=unit_price,
            amount=quantity * unit_price,
        )
    seeder.seed(
        "invoice_line",
        invoice=invoice2["id"],
        description="Seat fees",
        quantity=16,
        unit_price=4000,
        amount=64000,
    )
    credit = seeder.seed(
        "credit_note", invoice=invoice2["id"], reason="outage", amount=5000, issued_on="2026-01-08"
    )
    move_record(store, "credit_note", credit, "issued")
    move_record(store, "credit_note", credit, "applied")
    card = seeder.seed(
        "rate_card",
        contract=contract["id"],
        name="Delta 2026",
        per_minute=95,
        per_ticket=450,
        after_hours_uplift=40,
        effective_from="2026-01-01",
    )
    seeder.seed(
        "rate_card",
        contract=contract["id"],
        name="Delta 2027",
        per_minute=90,
        per_ticket=425,
        after_hours_uplift=35,
        effective_from="2026-09-01",
    )
    move_record(store, "rate_card", card, "active")
    seeder.seed(
        "rate_card",
        contract=contract2["id"],
        name="Epsilon Pilot",
        per_minute=110,
        per_ticket=550,
        after_hours_uplift=60,
        effective_from="2026-02-01",
    )


def test_client_contract_exposure_review_variant_exact(store, seeder):
    seed_clients_variant(seeder, store)
    expect_rows(
        report_result(store, "client_contract_exposure_review"),
        "client name status live_contracts seats monthly_fees credit_limit exposure_bp ",
        ("CLI-0002", "Beta Retail", "active", 1, 5, 45000, 50000, 9000),
        ("CLI-0004", "Delta Health", "active", 1, 16, 64000, 80000, 8000),
        ("CLI-0003", "Gamma Travel", "prospect", 1, 2, 10000, 20000, 5000),
        ("CLI-0005", "Epsilon Retail", "active", 1, 4, 18000, 40000, 4500),
        ("CLI-0001", "Alpha Retail", "active", 1, 10, 30000, 100000, 3000),
    )


def test_contract_invoice_reconciliation_review_variant_exact(store, seeder):
    seed_clients_variant(seeder, store)
    expect_rows(
        report_result(store, "contract_invoice_reconciliation_review"),
        "contract client status invoices invoiced_total lines_total credits_applied variance ",
        ("CON-0001", "CLI-0001", "active", 2, 18000, 18000, 1000, -1000),
        ("CON-0002", "CLI-0001", "draft", 0, 0, 0, 0, 0),
        ("CON-0003", "CLI-0002", "active", 1, 20000, 0, 0, 20000),
        ("CON-0004", "CLI-0003", "expiring", 0, 0, 0, 0, 0),
        ("CON-0005", "CLI-0004", "active", 2, 153600, 133000, 5000, 15600),
        ("CON-0006", "CLI-0005", "expiring", 1, 21600, 0, 0, 21600),
    )


def test_client_industry_concentration_review_variant_exact(store, seeder):
    seed_clients_variant(seeder, store)
    expect_rows(
        report_result(store, "client_industry_concentration_review"),
        "industry clients active_clients live_contracts monthly_fees credit_limits ",
        ("retail", 3, 3, 3, 93000, 190000),
        ("healthcare", 1, 1, 1, 64000, 80000),
        ("travel", 1, 0, 1, 10000, 20000),
    )


def test_client_country_review_variant_exact(store, seeder):
    seed_clients_variant(seeder, store)
    expect_rows(
        report_result(store, "client_country_review"),
        "country clients active_clients credit_limits live_fees ",
        ("IE", 1, 1, 80000, 64000),
        ("country-2", 1, 1, 50000, 45000),
        ("country-1", 1, 1, 100000, 30000),
        ("UK", 1, 1, 40000, 18000),
        ("country-3", 1, 0, 20000, 10000),
    )


def test_invoice_tax_rate_review_variant_exact(store, seeder):
    seed_clients_variant(seeder, store)
    expect_rows(
        report_result(store, "invoice_tax_rate_review"),
        "status invoices subtotal tax total tax_bp ",
        ("issued", 3, 94000, 14800, 108800, 1574),
        ("overdue", 2, 69000, 13800, 82800, 2000),
        ("paid", 1, 18000, 3600, 21600, 2000),
        ("void", 1, 7000, 0, 7000, 0),
    )


def test_client_status_funnel_review_variant_exact(store, seeder):
    seed_clients_variant(seeder, store)
    expect_rows(
        report_result(store, "client_status_funnel_review"),
        "status clients credit_limits live_contracts ",
        ("active", 4, 270000, 4),
        ("prospect", 1, 20000, 1),
    )


def test_account_manager_exposure_review_variant_exact(store, seeder):
    seed_clients_variant(seeder, store)
    expect_rows(
        report_result(store, "account_manager_exposure_review"),
        "manager clients active_clients live_contracts monthly_fees "
        "overdue_invoices overdue_total ",
        ("mgr-b", 3, 2, 3, 92000, 1, 76800),
        ("mgr-a", 2, 2, 2, 75000, 1, 6000),
    )


def test_rate_card_spread_review_variant_exact(store, seeder):
    seed_clients_variant(seeder, store)
    expect_rows(
        report_result(store, "rate_card_spread_review"),
        "contract cards active_cards min_per_minute max_per_minute "
        "min_per_ticket max_per_ticket max_uplift ",
        ("CON-0001", 2, 1, 100, 120, 500, 600, 50),
        ("CON-0003", 1, 0, 80, 80, 400, 400, 10),
        ("CON-0005", 2, 1, 90, 95, 425, 450, 40),
        ("CON-0006", 1, 0, 110, 110, 550, 550, 60),
    )
