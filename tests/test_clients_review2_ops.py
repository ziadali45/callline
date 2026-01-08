"""Second review depth tests for the clients group: exact figures."""

from __future__ import annotations

from harness import assert_desk_registered, cli_empty_reports, expect_rows, report_result
from test_clients_review_ops import seed_clients_review

REPORTS = [
    "client_country_review",
    "contract_status_value_review",
    "invoice_tax_rate_review",
    "rate_card_effective_review",
    "credit_note_age_review",
    "client_status_funnel_review",
]


def test_clients_review2_registered(store):
    assert_desk_registered(REPORTS, [], "clients")


def test_clients_review2_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("client_country_review", ()),
            ("contract_status_value_review", ()),
            ("invoice_tax_rate_review", ()),
            ("rate_card_effective_review", ("--as-of", "2026-01-15")),
            ("credit_note_age_review", ()),
            ("client_status_funnel_review", ()),
        ],
    )


def test_client_country_review_exact(store, seeder):
    seed_clients_review(seeder, store)
    expect_rows(
        report_result(store, "client_country_review"),
        "country clients active_clients credit_limits live_fees",
        ("country-2", 1, 1, 50000, 45000),
        ("country-1", 1, 1, 100000, 30000),
        ("country-3", 1, 0, 20000, 10000),
    )


def test_contract_status_value_review_exact(store, seeder):
    seed_clients_review(seeder, store)
    expect_rows(
        report_result(store, "contract_status_value_review"),
        "status contracts seats monthly_fees avg_fee first_start last_end",
        ("active", 2, 15, 75000, 37500, "2025-06-01", "2026-02-14"),
        ("draft", 1, 99, 99999, 99999, "2026-01-01", "2027-01-01"),
        ("expiring", 1, 2, 10000, 10000, "2026-01-01", "2026-04-15"),
    )


def test_invoice_tax_rate_review_exact(store, seeder):
    seed_clients_review(seeder, store)
    expect_rows(
        report_result(store, "invoice_tax_rate_review"),
        "status invoices subtotal tax total tax_bp",
        ("issued", 2, 30000, 2000, 32000, 666),
        ("overdue", 1, 5000, 1000, 6000, 2000),
        ("void", 1, 7000, 0, 7000, 0),
    )


def test_rate_card_effective_review_exact(store, seeder):
    seed_clients_review(seeder, store)
    expect_rows(
        report_result(store, "rate_card_effective_review", as_of="2026-01-15"),
        "horizon cards active_cards min_per_minute max_per_ticket",
        ("live", 2, 1, 80, 500),
        ("within_90", 1, 0, 120, 600),
    )


def test_credit_note_age_review_exact(store, seeder):
    seed_clients_review(seeder, store)
    expect_rows(
        report_result(store, "credit_note_age_review"),
        "reason notes amount avg_amount applied first_issued",
        ("goodwill", 1, 1000, 1000, 1, "2026-01-05"),
        ("billing_error", 1, 500, 500, 0, "2026-01-06"),
    )


def test_client_status_funnel_review_exact(store, seeder):
    seed_clients_review(seeder, store)
    expect_rows(
        report_result(store, "client_status_funnel_review"),
        "status clients credit_limits live_contracts",
        ("active", 2, 150000, 2),
        ("prospect", 1, 20000, 1),
    )
