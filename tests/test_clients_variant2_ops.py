"""Second variant scenario exact tests for the clients group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_clients_variant_ops import seed_clients_variant


def seed_clients_variant2(seeder, store):
    seed_clients_variant(seeder, store)

    zeta = seeder.seed(
        "client",
        name="Zeta Logistics",
        industry="logistics",
        account_manager="mgr-c",
        credit_limit=120000,
        country="DE",
    )
    eta = seeder.seed(
        "client",
        name="Eta Finance",
        industry="finance",
        account_manager="mgr-c",
        credit_limit=90000,
        country="UK",
    )
    theta = seeder.seed(
        "client",
        name="Theta Retail",
        industry="retail",
        account_manager="mgr-a",
        credit_limit=30000,
        country="IE",
    )
    for client in (zeta, eta):
        move_record(store, "client", client, "active")
    contracts = []
    for client, name, fee, seats, ends in (
        (zeta, "Zeta Core", 72000, 18, "2026-12-31"),
        (eta, "Eta Core", 54000, 12, "2026-10-31"),
        (theta, "Theta Pilot", 12000, 3, "2026-04-30"),
    ):
        contract = seeder.seed(
            "contract",
            client=client["id"],
            name=name,
            starts_on="2026-01-01",
            ends_on=ends,
            monthly_fee=fee,
            seat_commitment=seats,
            service_hours=120,
        )
        move_record(store, "contract", contract, "active")
        contracts.append(contract)
    move_record(store, "contract", contracts[2], "expiring")
    invoices = []
    for contract, subtotal, tax, due, statuses in (
        (contracts[0], 72000, 14400, "2026-02-20", ("issued",)),
        (contracts[0], 72000, 14400, "2026-01-20", ("issued", "overdue")),
        (contracts[1], 54000, 10800, "2026-02-10", ("issued", "paid")),
        (contracts[2], 12000, 2400, "2026-01-28", ("issued",)),
    ):
        invoice = seeder.seed(
            "client_invoice",
            contract=contract["id"],
            period_start="2026-01-01",
            period_end="2026-01-31",
            subtotal=subtotal,
            tax=tax,
            total=subtotal + tax,
            due_on=due,
        )
        for status in statuses:
            move_record(store, "client_invoice", invoice, status)
        invoices.append(invoice)
    for invoice, description, quantity, unit_price in (
        (invoices[0], "Seat fees", 18, 3500),
        (invoices[0], "Usage", 1, 9000),
        (invoices[1], "Seat fees", 18, 4000),
        (invoices[2], "Seat fees", 12, 4500),
        (invoices[3], "Pilot seats", 3, 4000),
    ):
        seeder.seed(
            "invoice_line",
            invoice=invoice["id"],
            description=description,
            quantity=quantity,
            unit_price=unit_price,
            amount=quantity * unit_price,
        )
    credit = seeder.seed(
        "credit_note",
        invoice=invoices[1]["id"],
        reason="service_credit",
        amount=7200,
        issued_on="2026-01-22",
    )
    move_record(store, "credit_note", credit, "issued")
    move_record(store, "credit_note", credit, "applied")
    seeder.seed(
        "credit_note",
        invoice=invoices[0]["id"],
        reason="goodwill",
        amount=2000,
        issued_on="2026-01-25",
    )
    for contract, name, per_minute, per_ticket, uplift, effective in (
        (contracts[0], "Zeta 2026", 85, 400, 30, "2026-01-01"),
        (contracts[0], "Zeta Mid", 82, 390, 28, "2026-07-01"),
        (contracts[1], "Eta 2026", 92, 440, 38, "2026-01-01"),
        (contracts[2], "Theta Pilot", 115, 575, 65, "2026-01-01"),
    ):
        card = seeder.seed(
            "rate_card",
            contract=contract["id"],
            name=name,
            per_minute=per_minute,
            per_ticket=per_ticket,
            after_hours_uplift=uplift,
            effective_from=effective,
        )
        if effective == "2026-01-01":
            move_record(store, "rate_card", card, "active")


def test_client_contract_exposure_review_variant2_exact(store, seeder):
    seed_clients_variant2(seeder, store)
    expect_rows(
        report_result(store, "client_contract_exposure_review"),
        "client name status live_contracts seats monthly_fees credit_limit exposure_bp ",
        ("CLI-0002", "Beta Retail", "active", 1, 5, 45000, 50000, 9000),
        ("CLI-0004", "Delta Health", "active", 1, 16, 64000, 80000, 8000),
        ("CLI-0006", "Zeta Logistics", "active", 1, 18, 72000, 120000, 6000),
        ("CLI-0007", "Eta Finance", "active", 1, 12, 54000, 90000, 6000),
        ("CLI-0003", "Gamma Travel", "prospect", 1, 2, 10000, 20000, 5000),
        ("CLI-0005", "Epsilon Retail", "active", 1, 4, 18000, 40000, 4500),
        ("CLI-0008", "Theta Retail", "prospect", 1, 3, 12000, 30000, 4000),
        ("CLI-0001", "Alpha Retail", "active", 1, 10, 30000, 100000, 3000),
    )


def test_contract_invoice_reconciliation_review_variant2_exact(store, seeder):
    seed_clients_variant2(seeder, store)
    expect_rows(
        report_result(store, "contract_invoice_reconciliation_review"),
        "contract client status invoices invoiced_total lines_total credits_applied variance ",
        ("CON-0001", "CLI-0001", "active", 2, 18000, 18000, 1000, -1000),
        ("CON-0002", "CLI-0001", "draft", 0, 0, 0, 0, 0),
        ("CON-0003", "CLI-0002", "active", 1, 20000, 0, 0, 20000),
        ("CON-0004", "CLI-0003", "expiring", 0, 0, 0, 0, 0),
        ("CON-0005", "CLI-0004", "active", 2, 153600, 133000, 5000, 15600),
        ("CON-0006", "CLI-0005", "expiring", 1, 21600, 0, 0, 21600),
        ("CON-0007", "CLI-0006", "active", 2, 172800, 144000, 7200, 21600),
        ("CON-0008", "CLI-0007", "active", 1, 64800, 54000, 0, 10800),
        ("CON-0009", "CLI-0008", "expiring", 1, 14400, 12000, 0, 2400),
    )


def test_invoice_due_bucket_review_variant2_exact(store, seeder):
    seed_clients_variant2(seeder, store)
    expect_rows(
        report_result(store, "invoice_due_bucket_review", as_of="2026-01-15"),
        "bucket invoices total tax earliest_due latest_due ",
        ("61-90", 1, 20000, 0, "2025-10-17", "2025-10-17"),
        ("1-30", 2, 82800, 13800, "2025-12-16", "2026-01-05"),
        ("current", 5, 276000, 46000, "2026-01-20", "2026-02-20"),
    )


def test_client_industry_concentration_review_variant2_exact(store, seeder):
    seed_clients_variant2(seeder, store)
    expect_rows(
        report_result(store, "client_industry_concentration_review"),
        "industry clients active_clients live_contracts monthly_fees credit_limits ",
        ("retail", 4, 3, 4, 105000, 220000),
        ("logistics", 1, 1, 1, 72000, 120000),
        ("healthcare", 1, 1, 1, 64000, 80000),
        ("finance", 1, 1, 1, 54000, 90000),
        ("travel", 1, 0, 1, 10000, 20000),
    )


def test_contract_expiry_horizon_review_variant2_exact(store, seeder):
    seed_clients_variant2(seeder, store)
    expect_rows(
        report_result(store, "contract_expiry_horizon_review", as_of="2026-01-15"),
        "horizon contracts seats monthly_fees earliest_end ",
        ("expired", 1, 5, 45000, "2026-01-10"),
        ("0-30", 1, 10, 30000, "2026-02-14"),
        ("31-90", 1, 2, 10000, "2026-04-15"),
        ("91-180", 2, 7, 30000, "2026-04-30"),
        ("180+", 3, 46, 190000, "2026-09-30"),
    )


def test_rate_card_spread_review_variant2_exact(store, seeder):
    seed_clients_variant2(seeder, store)
    expect_rows(
        report_result(store, "rate_card_spread_review"),
        "contract cards active_cards min_per_minute max_per_minute "
        "min_per_ticket max_per_ticket max_uplift ",
        ("CON-0001", 2, 1, 100, 120, 500, 600, 50),
        ("CON-0003", 1, 0, 80, 80, 400, 400, 10),
        ("CON-0005", 2, 1, 90, 95, 425, 450, 40),
        ("CON-0006", 1, 0, 110, 110, 550, 550, 60),
        ("CON-0007", 2, 1, 82, 85, 390, 400, 30),
        ("CON-0008", 1, 1, 92, 92, 440, 440, 38),
        ("CON-0009", 1, 1, 115, 115, 575, 575, 65),
    )


def test_credit_note_reason_review_variant2_exact(store, seeder):
    seed_clients_variant2(seeder, store)
    expect_rows(
        report_result(store, "credit_note_reason_review"),
        "reason status notes amount first_issued last_issued ",
        ("billing_error", "draft", 1, 500, "2026-01-06", "2026-01-06"),
        ("goodwill", "applied", 1, 1000, "2026-01-05", "2026-01-05"),
        ("goodwill", "draft", 1, 2000, "2026-01-25", "2026-01-25"),
        ("outage", "applied", 1, 5000, "2026-01-08", "2026-01-08"),
        ("service_credit", "applied", 1, 7200, "2026-01-22", "2026-01-22"),
    )


def test_account_manager_exposure_review_variant2_exact(store, seeder):
    seed_clients_variant2(seeder, store)
    expect_rows(
        report_result(store, "account_manager_exposure_review"),
        "manager clients active_clients live_contracts monthly_fees "
        "overdue_invoices overdue_total ",
        ("mgr-c", 2, 2, 2, 126000, 1, 86400),
        ("mgr-b", 3, 2, 3, 92000, 1, 76800),
        ("mgr-a", 3, 2, 3, 87000, 1, 6000),
    )
