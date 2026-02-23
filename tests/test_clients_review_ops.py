"""Review depth tests for the clients group: exact cross-entity figures."""

from __future__ import annotations

from harness import (
    assert_desk_registered,
    cli_empty_reports,
    expect_rows,
    move_record,
    report_result,
)

REPORTS = [
    "client_contract_exposure_review",
    "contract_invoice_reconciliation_review",
    "invoice_due_bucket_review",
    "client_industry_concentration_review",
    "contract_expiry_horizon_review",
    "rate_card_spread_review",
    "credit_note_reason_review",
    "account_manager_exposure_review",
]


def test_clients_review_registered(store):
    assert_desk_registered(REPORTS, [], "clients")


def test_clients_review_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("client_contract_exposure_review", ()),
            ("contract_invoice_reconciliation_review", ()),
            ("invoice_due_bucket_review", ("--as-of", "2026-01-15")),
            ("client_industry_concentration_review", ()),
            ("contract_expiry_horizon_review", ("--as-of", "2026-01-15")),
            ("rate_card_spread_review", ()),
            ("credit_note_reason_review", ()),
            ("account_manager_exposure_review", ()),
        ],
    )


def seed_clients_review(seeder, store):

    alpha = seeder.seed(
        "client",
        name="Alpha Retail",
        industry="retail",
        account_manager="mgr-a",
        credit_limit=100000,
    )
    beta = seeder.seed(
        "client", name="Beta Retail", industry="retail", account_manager="mgr-a", credit_limit=50000
    )
    gamma = seeder.seed(
        "client",
        name="Gamma Travel",
        industry="travel",
        account_manager="mgr-b",
        credit_limit=20000,
    )
    move_record(store, "client", alpha, "active")
    move_record(store, "client", beta, "active")
    c1 = seeder.seed(
        "contract",
        client=alpha["id"],
        monthly_fee=30000,
        seat_commitment=10,
        service_hours=100,
        starts_on="2026-01-01",
        ends_on="2026-02-14",
    )
    seeder.seed(
        "contract",
        client=alpha["id"],
        monthly_fee=99999,
        seat_commitment=99,
        service_hours=9,
        starts_on="2026-01-01",
        ends_on="2027-01-01",
    )
    c3 = seeder.seed(
        "contract",
        client=beta["id"],
        monthly_fee=45000,
        seat_commitment=5,
        service_hours=50,
        starts_on="2025-06-01",
        ends_on="2026-01-10",
    )
    c4 = seeder.seed(
        "contract",
        client=gamma["id"],
        monthly_fee=10000,
        seat_commitment=2,
        service_hours=20,
        starts_on="2026-01-01",
        ends_on="2026-04-15",
    )
    move_record(store, "contract", c1, "active")
    move_record(store, "contract", c3, "active")
    move_record(store, "contract", c4, "active")
    move_record(store, "contract", c4, "expiring")
    i1 = seeder.seed(
        "client_invoice",
        contract=c1["id"],
        subtotal=10000,
        tax=2000,
        total=12000,
        period_start="2025-12-01",
        period_end="2025-12-31",
        due_on="2026-01-20",
    )
    i2 = seeder.seed(
        "client_invoice",
        contract=c1["id"],
        subtotal=5000,
        tax=1000,
        total=6000,
        period_start="2025-11-01",
        period_end="2025-11-30",
        due_on="2025-12-16",
    )
    i3 = seeder.seed(
        "client_invoice",
        contract=c3["id"],
        subtotal=20000,
        tax=0,
        total=20000,
        period_start="2025-09-01",
        period_end="2025-09-30",
        due_on="2025-10-17",
    )
    i4 = seeder.seed(
        "client_invoice",
        contract=c3["id"],
        subtotal=7000,
        tax=0,
        total=7000,
        period_start="2025-12-01",
        period_end="2025-12-31",
        due_on="2026-01-01",
    )
    move_record(store, "client_invoice", i1, "issued")
    move_record(store, "client_invoice", i2, "issued")
    move_record(store, "client_invoice", i2, "overdue")
    move_record(store, "client_invoice", i3, "issued")
    move_record(store, "client_invoice", i4, "void")
    seeder.seed("invoice_line", invoice=i1["id"], quantity=2, unit_price=5000, amount=10000)
    seeder.seed("invoice_line", invoice=i1["id"], quantity=1, unit_price=2000, amount=2000)
    seeder.seed("invoice_line", invoice=i2["id"], quantity=3, unit_price=2000, amount=6000)
    n1 = seeder.seed(
        "credit_note", invoice=i1["id"], reason="goodwill", amount=1000, issued_on="2026-01-05"
    )
    seeder.seed(
        "credit_note", invoice=i1["id"], reason="billing_error", amount=500, issued_on="2026-01-06"
    )
    move_record(store, "credit_note", n1, "issued")
    move_record(store, "credit_note", n1, "applied")
    r1 = seeder.seed(
        "rate_card",
        contract=c1["id"],
        per_minute=100,
        per_ticket=500,
        after_hours_uplift=25,
        effective_from="2026-01-01",
    )
    seeder.seed(
        "rate_card",
        contract=c1["id"],
        per_minute=120,
        per_ticket=600,
        after_hours_uplift=50,
        effective_from="2026-02-01",
    )
    r3 = seeder.seed(
        "rate_card",
        contract=c3["id"],
        per_minute=80,
        per_ticket=400,
        after_hours_uplift=10,
        effective_from="2025-06-01",
    )
    move_record(store, "rate_card", r1, "active")
    move_record(store, "rate_card", r3, "active")
    move_record(store, "rate_card", r3, "superseded")


def test_client_contract_exposure_review_exact(store, seeder):
    seed_clients_review(seeder, store)
    expect_rows(
        report_result(store, "client_contract_exposure_review"),
        "client name status live_contracts seats monthly_fees credit_limit exposure_bp ",
        ("CLI-0002", "Beta Retail", "active", 1, 5, 45000, 50000, 9000),
        ("CLI-0003", "Gamma Travel", "prospect", 1, 2, 10000, 20000, 5000),
        ("CLI-0001", "Alpha Retail", "active", 1, 10, 30000, 100000, 3000),
    )


def test_contract_invoice_reconciliation_review_exact(store, seeder):
    seed_clients_review(seeder, store)
    expect_rows(
        report_result(store, "contract_invoice_reconciliation_review"),
        "contract client status invoices invoiced_total lines_total credits_applied variance ",
        ("CON-0001", "CLI-0001", "active", 2, 18000, 18000, 1000, -1000),
        ("CON-0002", "CLI-0001", "draft", 0, 0, 0, 0, 0),
        ("CON-0003", "CLI-0002", "active", 1, 20000, 0, 0, 20000),
        ("CON-0004", "CLI-0003", "expiring", 0, 0, 0, 0, 0),
    )


def test_invoice_due_bucket_review_exact(store, seeder):
    seed_clients_review(seeder, store)
    expect_rows(
        report_result(store, "invoice_due_bucket_review", as_of="2026-01-15"),
        "bucket invoices total tax earliest_due latest_due ",
        ("61-90", 1, 20000, 0, "2025-10-17", "2025-10-17"),
        ("1-30", 1, 6000, 1000, "2025-12-16", "2025-12-16"),
        ("current", 1, 12000, 2000, "2026-01-20", "2026-01-20"),
    )


def test_client_industry_concentration_review_exact(store, seeder):
    seed_clients_review(seeder, store)
    expect_rows(
        report_result(store, "client_industry_concentration_review"),
        "industry clients active_clients live_contracts monthly_fees credit_limits ",
        ("retail", 2, 2, 2, 75000, 150000),
        ("travel", 1, 0, 1, 10000, 20000),
    )


def test_contract_expiry_horizon_review_exact(store, seeder):
    seed_clients_review(seeder, store)
    expect_rows(
        report_result(store, "contract_expiry_horizon_review", as_of="2026-01-15"),
        "horizon contracts seats monthly_fees earliest_end ",
        ("expired", 1, 5, 45000, "2026-01-10"),
        ("0-30", 1, 10, 30000, "2026-02-14"),
        ("31-90", 1, 2, 10000, "2026-04-15"),
    )


def test_rate_card_spread_review_exact(store, seeder):
    seed_clients_review(seeder, store)
    expect_rows(
        report_result(store, "rate_card_spread_review"),
        "contract cards active_cards min_per_minute max_per_minute "
        "min_per_ticket max_per_ticket max_uplift ",
        ("CON-0001", 2, 1, 100, 120, 500, 600, 50),
        ("CON-0003", 1, 0, 80, 80, 400, 400, 10),
    )


def test_credit_note_reason_review_exact(store, seeder):
    seed_clients_review(seeder, store)
    expect_rows(
        report_result(store, "credit_note_reason_review"),
        "reason status notes amount first_issued last_issued ",
        ("billing_error", "draft", 1, 500, "2026-01-06", "2026-01-06"),
        ("goodwill", "applied", 1, 1000, "2026-01-05", "2026-01-05"),
    )


def test_account_manager_exposure_review_exact(store, seeder):
    seed_clients_review(seeder, store)
    expect_rows(
        report_result(store, "account_manager_exposure_review"),
        "manager clients active_clients live_contracts monthly_fees "
        "overdue_invoices overdue_total ",
        ("mgr-a", 2, 2, 2, 75000, 1, 6000),
        ("mgr-b", 1, 0, 1, 10000, 0, 0),
    )
