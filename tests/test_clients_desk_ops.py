"""Exact-figure scenarios for the clients-desk reports and actions.

One shared account book seeds eight clients with contracts, rate cards,
invoices, lines, and credit notes; every report assertion is the whole
ordered row list hand-computed from that book at 2026-06-01. Ratios are
integer basis points, commitments are seats and service hours, and no
figure is a money ageing figure. Action payloads are exact dicts and
refusals assert their stable code with the named tables unchanged.
"""

from callline import actions_clients_desk, records, reports_clients_desk, reports_clients_lifecycle
from callline.reports_engine import REPORTS
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    expect_rows,
    refuse_action,
    report_result,
    status_of,
    walk_record,
)

REGISTERED = (actions_clients_desk, reports_clients_desk, reports_clients_lifecycle)
AS_OF = "2026-06-01"
REPORT_NAMES = (
    "client_portfolio_by_manager",
    "client_health_flags",
    "client_seat_concentration",
    "contract_term_bands",
    "contract_elapsed_bands",
    "contract_end_horizon_counts",
    "rate_card_freshness_bands",
    "client_mix_by_industry",
    "client_mix_by_country",
    "contract_pipeline_by_status",
    "draft_contract_pipeline_by_client",
    "rate_card_coverage_by_contract",
    "rate_card_uplift_by_manager",
    "manager_expiry_load",
    "client_contract_depth",
    "invoice_cadence_by_client",
    "credit_note_reason_mix",
    "invoice_line_mix_by_client",
    "seat_hour_intensity_by_client",
)
ASSIGN = "assign_account_manager"
ACTIVATE = "activate_prospect_with_contract"
FLAG = "flag_expiring_contracts"
END = "end_contract_cleanly"
CHURN = "churn_client_cleanly"
ACTION_NAMES = (ASSIGN, ACTIVATE, FLAG, END, CHURN)
PATHS = {
    ("client", "active"): ("active",),
    ("client", "suspended"): ("active", "suspended"),
    ("client", "churned"): ("churned",),
    ("contract", "active"): ("active",),
    ("contract", "expiring"): ("active", "expiring"),
    ("contract", "ended"): ("active", "expiring", "ended"),
    ("rate_card", "active"): ("active",),
    ("rate_card", "superseded"): ("active", "superseded"),
    ("client_invoice", "issued"): ("issued",),
    ("client_invoice", "overdue"): ("issued", "overdue"),
    ("client_invoice", "paid"): ("issued", "paid"),
    ("client_invoice", "void"): ("void",),
    ("credit_note", "issued"): ("issued",),
    ("credit_note", "applied"): ("issued", "applied"),
    ("credit_note", "void"): ("void",),
    ("invoice_line", "void"): ("void",),
}
# name, industry, country, manager, status
CLIENTS = [
    ("Alpha Retail", "retail", "EG", "Maya", "active"),
    ("Beta Travel", "travel", "EG", "Maya", "active"),
    ("Gamma Health", "health", "SA", "Omar", "suspended"),
    ("Delta Energy", "energy", "EG", None, "prospect"),
    ("Epsilon Media", "media", "AE", "Omar", "churned"),
    ("Zeta Logistics", "logistics", "EG", None, "active"),
    ("Eta Foods", "foods", "SA", "Maya", "prospect"),
    ("Theta Bank", "finance", "EG", "Omar", "active"),
]
# contract, client index, starts, ends, seats, hours, status
CONTRACTS = [
    ("Alpha core", 0, "2025-07-01", "2026-12-31", 40, 180, "active"),
    ("Alpha flex", 0, "2026-01-01", "2026-06-20", 10, 30, "expiring"),
    ("Beta main", 1, "2026-01-01", "2027-03-31", 20, 100, "active"),
    ("Beta seasonal", 1, "2025-01-01", "2025-12-31", 5, 20, "ended"),
    ("Gamma care", 2, "2026-02-01", "2026-08-31", 15, 90, "active"),
    ("Delta pilot", 3, "2026-07-01", "2026-09-30", 8, 40, "draft"),
    ("Epsilon old", 4, "2024-01-01", "2025-06-30", 12, 60, "ended"),
    ("Zeta freight", 5, "2026-03-01", "2026-05-31", 25, 150, "active"),
    ("Zeta expansion", 5, "2026-06-15", "2027-06-14", 30, 150, "draft"),
    ("Theta core", 7, "2025-10-01", "2026-09-30", 35, 140, "active"),
    ("Theta pilot", 7, "2026-05-01", "2026-07-31", 5, 10, "draft"),
    ("Eta trial", 6, "2026-08-01", "2026-10-31", 6, 24, "draft"),
]
# card, contract index, effective, uplift, status
CARDS = [
    ("Alpha base", 0, "2025-07-01", 50, "active"),
    ("Alpha peak", 0, "2026-03-01", 60, "active"),
    ("Alpha old", 0, "2025-09-01", 40, "superseded"),
    ("Alpha legacy", 0, "2025-08-01", 35, "superseded"),
    ("Flex draft", 1, "2026-05-01", 45, "draft"),
    ("Beta base", 2, "2026-01-01", 20, "active"),
    ("Beta next", 2, "2026-09-01", 25, "draft"),
    ("Gamma draft", 4, "2026-02-01", 30, "draft"),
    ("Zeta base", 7, "2026-03-01", 30, "active"),
    ("Zeta old", 7, "2026-04-01", 28, "superseded"),
    ("Theta base", 9, "2025-10-01", 25, "active"),
    ("Theta old", 9, "2026-01-01", 22, "superseded"),
    ("Delta draft", 5, "2026-07-01", 15, "draft"),
    ("Epsilon old", 6, "2024-06-01", 10, "superseded"),
]
# contract index, period start, period end, due, status
INVOICES = [
    (0, "2026-01-01", "2026-01-31", "2026-02-15", "paid"),
    (0, "2026-02-01", "2026-02-28", "2026-03-15", "paid"),
    (0, "2026-03-01", "2026-03-31", "2026-04-15", "issued"),
    (0, "2026-04-01", "2026-04-30", "2026-05-15", "overdue"),
    (0, "2026-05-01", "2026-05-31", "2026-06-15", "draft"),
    (1, "2026-05-01", "2026-05-31", "2026-06-10", "issued"),
    (2, "2026-04-01", "2026-04-30", "2026-05-15", "paid"),
    (2, "2026-05-01", "2026-05-31", "2026-06-15", "issued"),
    (4, "2026-05-01", "2026-05-31", "2026-05-20", "overdue"),
    (7, "2026-03-01", "2026-03-31", "2026-04-15", "issued"),
    (9, "2026-05-01", "2026-05-31", "2026-06-15", "issued"),
    (3, "2025-12-01", "2025-12-31", "2026-01-15", "paid"),
]
# invoice index, description, quantity, status
LINES = [
    (2, "seat fees", 40, "open"),
    (2, "call minutes", 1000, "open"),
    (2, "adjustment", 1, "void"),
    (5, "seat fees", 10, "open"),
    (7, "seat fees", 20, "open"),
    (7, "call minutes", 800, "open"),
    (7, "adjustment", 2, "open"),
    (8, "ticket fees", 45, "open"),
    (10, "seat fees", 35, "open"),
    (10, "ticket fees", 60, "open"),
]
# invoice index, reason, issued_on, amount, status
NOTES = [
    (2, "goodwill", "2026-04-10", 1000, "issued"),
    (3, "goodwill", "2026-05-20", 1500, "applied"),
    (7, "service_failure", "2026-05-25", 2000, "issued"),
    (10, "service_failure", "2026-05-28", 500, "applied"),
    (5, "billing_error", "2026-05-15", 700, "draft"),
    (8, "goodwill", "2026-05-22", 300, "void"),
]


def put(store, seeder, entity, target, **values):
    record = seeder.seed(entity, **values)
    steps = PATHS.get((entity, target), ())
    return walk_record(store, entity, record, *steps) if steps else record


def account_book(store, seeder):
    clients = [
        put(
            store,
            seeder,
            "client",
            status,
            name=name,
            industry=industry,
            country=country,
            account_manager=manager,
            contact_name=f"{name} lead",
            contact_email=f"{name.split()[0].lower()}@example.test",
            credit_limit=100000,
        )
        for name, industry, country, manager, status in CLIENTS
    ]
    contracts = [
        put(
            store,
            seeder,
            "contract",
            status,
            client=clients[owner]["id"],
            name=name,
            starts_on=starts,
            ends_on=ends,
            monthly_fee=50000,
            seat_commitment=seats,
            service_hours=hours,
        )
        for name, owner, starts, ends, seats, hours, status in CONTRACTS
    ]
    cards = [
        put(
            store,
            seeder,
            "rate_card",
            status,
            contract=contracts[on]["id"],
            name=name,
            per_minute=20,
            per_ticket=500,
            after_hours_uplift=uplift,
            effective_from=effective,
        )
        for name, on, effective, uplift, status in CARDS
    ]
    invoices = [
        put(
            store,
            seeder,
            "client_invoice",
            status,
            contract=contracts[on]["id"],
            period_start=start,
            period_end=end,
            subtotal=10000,
            tax=2000,
            total=12000,
            due_on=due,
        )
        for on, start, end, due, status in INVOICES
    ]
    for on, description, quantity, status in LINES:
        put(
            store,
            seeder,
            "invoice_line",
            status,
            invoice=invoices[on]["id"],
            description=description,
            quantity=quantity,
            unit_price=100,
            amount=quantity * 100,
        )
    notes = [
        put(
            store,
            seeder,
            "credit_note",
            status,
            invoice=invoices[on]["id"],
            reason=reason,
            amount=amount,
            issued_on=issued_on,
        )
        for on, reason, issued_on, amount, status in NOTES
    ]
    return {
        "clients": clients,
        "contracts": contracts,
        "cards": cards,
        "invoices": invoices,
        "notes": notes,
    }


def test_clients_desk_registration_and_empty_quiet(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "clients")
    assert len(REPORT_NAMES) == 19 and len(ACTION_NAMES) == 5
    for name in REPORT_NAMES:
        assert "CAST(" not in REPORTS[name].sql.upper(), name
    banded = {
        "contract_term_bands": (
            "band contracts live_contracts seats service_hours share_bp",
            [
                ("0-90", 0, 0, 0, 0, 0),
                ("91-180", 0, 0, 0, 0, 0),
                ("181-365", 0, 0, 0, 0, 0),
                ("366+", 0, 0, 0, 0, 0),
            ],
        ),
        "contract_elapsed_bands": (
            "band contracts seats service_hours share_bp",
            [
                ("not_started", 0, 0, 0, 0),
                ("0-25", 0, 0, 0, 0),
                ("26-50", 0, 0, 0, 0),
                ("51-75", 0, 0, 0, 0),
                ("76-100", 0, 0, 0, 0),
                ("past_end", 0, 0, 0, 0),
            ],
        ),
        "contract_end_horizon_counts": (
            "band contracts clients seats service_hours share_bp urgent_contracts",
            [
                ("past_end", 0, 0, 0, 0, 0, 0),
                ("0-30", 0, 0, 0, 0, 0, 0),
                ("31-90", 0, 0, 0, 0, 0, 0),
                ("91-180", 0, 0, 0, 0, 0, 0),
                ("181+", 0, 0, 0, 0, 0, 0),
            ],
        ),
        "rate_card_freshness_bands": (
            "band cards contracts clients max_uplift_pct share_bp",
            [
                ("0-90", 0, 0, 0, 0, 0),
                ("91-180", 0, 0, 0, 0, 0),
                ("181-365", 0, 0, 0, 0, 0),
                ("366+", 0, 0, 0, 0, 0),
            ],
        ),
    }
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF, banded)


def test_manager_portfolio_health_and_concentration_exact(store, seeder):
    account_book(store, seeder)
    result = report_result(store, "client_portfolio_by_manager")
    assert result["alerts"] == 1
    expect_rows(
        result,
        "manager clients active_clients prospects suspended_clients "
        "churned_clients live_contracts seats service_hours seat_share_bp",
        ("Maya", 3, 2, 1, 0, 0, 3, 70, 310, 4827),
        ("Omar", 3, 1, 0, 1, 1, 2, 50, 230, 3448),
        ("unassigned", 2, 1, 1, 0, 0, 1, 25, 150, 1724),
    )
    health = report_result(store, "client_health_flags", as_of=AS_OF)
    assert health["alerts"] == 2
    expect_rows(
        health,
        "client status live_contracts expiring_contracts past_end_contracts "
        "uncovered_contracts overdue_invoices draft_invoices risk_points health_state",
        ("Gamma Health", "suspended", 1, 0, 0, 1, 1, 0, 7, "suspended"),
        ("Alpha Retail", "active", 2, 1, 0, 1, 1, 1, 6, "rate_gap"),
        ("Zeta Logistics", "active", 1, 0, 1, 0, 0, 0, 2, "attention"),
        ("Beta Travel", "active", 1, 0, 0, 0, 0, 0, 0, "healthy"),
        ("Delta Energy", "prospect", 0, 0, 0, 0, 0, 0, 0, "prospect"),
        ("Epsilon Media", "churned", 0, 0, 0, 0, 0, 0, 0, "churned"),
        ("Eta Foods", "prospect", 0, 0, 0, 0, 0, 0, 0, "prospect"),
        ("Theta Bank", "active", 1, 0, 0, 0, 0, 0, 0, "healthy"),
    )
    seats = report_result(store, "client_seat_concentration")
    assert seats["alerts"] == 1
    expect_rows(
        seats,
        "client live_contracts seats service_hours seat_share_bp hour_share_bp cumulative_seat_bp",
        ("Alpha Retail", 2, 50, 210, 3448, 3043, 3448),
        ("Theta Bank", 1, 35, 140, 2413, 2028, 5862),
        ("Zeta Logistics", 1, 25, 150, 1724, 2173, 7586),
        ("Beta Travel", 1, 20, 100, 1379, 1449, 8965),
        ("Gamma Health", 1, 15, 90, 1034, 1304, 10000),
    )


def test_contract_term_and_elapsed_bands_exact(store, seeder):
    account_book(store, seeder)
    term = report_result(store, "contract_term_bands")
    assert term["alerts"] == 0
    expect_rows(
        term,
        "band contracts live_contracts seats service_hours share_bp",
        ("0-90", 0, 0, 0, 0, 0),
        ("91-180", 2, 2, 35, 180, 3333),
        ("181-365", 2, 2, 50, 230, 3333),
        ("366+", 2, 2, 60, 280, 3333),
    )
    elapsed = report_result(store, "contract_elapsed_bands", as_of=AS_OF)
    assert elapsed["alerts"] == 1
    expect_rows(
        elapsed,
        "band contracts seats service_hours share_bp",
        ("not_started", 0, 0, 0, 0),
        ("0-25", 0, 0, 0, 0),
        ("26-50", 1, 20, 100, 1666),
        ("51-75", 3, 90, 410, 5000),
        ("76-100", 1, 10, 30, 1666),
        ("past_end", 1, 25, 150, 1666),
    )


def test_end_horizon_and_rate_card_freshness_exact(store, seeder):
    account_book(store, seeder)
    horizon = report_result(store, "contract_end_horizon_counts", as_of=AS_OF)
    assert horizon["alerts"] == 2
    expect_rows(
        horizon,
        "band contracts clients seats service_hours share_bp urgent_contracts",
        ("past_end", 1, 1, 25, 150, 1666, 1),
        ("0-30", 1, 1, 10, 30, 1666, 1),
        ("31-90", 0, 0, 0, 0, 0, 0),
        ("91-180", 2, 2, 50, 230, 3333, 0),
        ("181+", 2, 2, 60, 280, 3333, 0),
    )
    fresh = report_result(store, "rate_card_freshness_bands", as_of=AS_OF)
    assert fresh["alerts"] == 1
    expect_rows(
        fresh,
        "band cards contracts clients max_uplift_pct share_bp",
        ("0-90", 0, 0, 0, 0, 0),
        ("91-180", 3, 3, 3, 60, 6000),
        ("181-365", 2, 2, 2, 50, 4000),
        ("366+", 0, 0, 0, 0, 0),
    )


def test_client_mix_by_industry_and_country_exact(store, seeder):
    account_book(store, seeder)
    industry = report_result(store, "client_mix_by_industry")
    assert industry["alerts"] == 1
    expect_rows(
        industry,
        "industry clients active_clients prospects suspended_clients churned_clients "
        "live_contracts seats service_hours client_share_bp active_bp",
        ("retail", 1, 1, 0, 0, 0, 2, 50, 210, 1250, 10000),
        ("finance", 1, 1, 0, 0, 0, 1, 35, 140, 1250, 10000),
        ("logistics", 1, 1, 0, 0, 0, 1, 25, 150, 1250, 10000),
        ("travel", 1, 1, 0, 0, 0, 1, 20, 100, 1250, 10000),
        ("health", 1, 0, 0, 1, 0, 1, 15, 90, 1250, 0),
        ("energy", 1, 0, 1, 0, 0, 0, 0, 0, 1250, 0),
        ("foods", 1, 0, 1, 0, 0, 0, 0, 0, 1250, 0),
        ("media", 1, 0, 0, 0, 1, 0, 0, 0, 1250, 0),
    )
    country = report_result(store, "client_mix_by_country")
    assert country["alerts"] == 1
    expect_rows(
        country,
        "country clients active_clients prospects suspended_clients churned_clients "
        "live_contracts seats service_hours managers unassigned_clients seat_share_bp",
        ("EG", 5, 4, 1, 0, 0, 5, 130, 600, 2, 2, 8965),
        ("SA", 2, 0, 1, 1, 0, 1, 15, 90, 2, 0, 1034),
        ("AE", 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0),
    )


def test_contract_pipeline_and_draft_book_exact(store, seeder):
    account_book(store, seeder)
    pipeline = report_result(store, "contract_pipeline_by_status")
    assert pipeline["alerts"] == 1
    expect_rows(
        pipeline,
        "status contracts clients seats service_hours share_bp avg_seats_x100 "
        "hours_per_seat_x100 earliest_start latest_end avg_term_days",
        ("draft", 4, 4, 49, 224, 3333, 1225, 457, "2026-05-01", "2027-06-14", 159),
        ("active", 5, 5, 135, 660, 4166, 2700, 488, "2025-07-01", "2027-03-31", 333),
        ("expiring", 1, 1, 10, 30, 833, 1000, 300, "2026-01-01", "2026-06-20", 170),
        ("ended", 2, 2, 17, 80, 1666, 850, 470, "2024-01-01", "2025-12-31", 455),
    )
    drafts = report_result(store, "draft_contract_pipeline_by_client")
    assert drafts["alerts"] == 1
    expect_rows(
        drafts,
        "client client_status manager draft_contracts seats service_hours next_start "
        "latest_end draft_seat_share_bp readiness",
        (
            "Zeta Logistics",
            "active",
            "unassigned",
            1,
            30,
            150,
            "2026-06-15",
            "2027-06-14",
            6122,
            "expansion",
        ),
        (
            "Delta Energy",
            "prospect",
            "unassigned",
            1,
            8,
            40,
            "2026-07-01",
            "2026-09-30",
            1632,
            "onboarding",
        ),
        ("Eta Foods", "prospect", "Maya", 1, 6, 24, "2026-08-01", "2026-10-31", 1224, "onboarding"),
        ("Theta Bank", "active", "Omar", 1, 5, 10, "2026-05-01", "2026-07-31", 1020, "expansion"),
    )


def test_rate_card_coverage_and_uplift_ownership_exact(store, seeder):
    account_book(store, seeder)
    coverage = report_result(store, "rate_card_coverage_by_contract")
    assert coverage["alerts"] == 2
    expect_rows(
        coverage,
        "contract client contract_status seats service_hours active_cards draft_cards "
        "superseded_cards latest_active_from max_active_uplift_pct uncovered coverage_state",
        ("Gamma care", "Gamma Health", "active", 15, 90, 0, 1, 0, None, 0, 1, "draft_pending"),
        ("Alpha flex", "Alpha Retail", "expiring", 10, 30, 0, 1, 0, None, 0, 1, "draft_pending"),
        ("Alpha core", "Alpha Retail", "active", 40, 180, 2, 0, 2, "2026-03-01", 60, 0, "covered"),
        ("Theta core", "Theta Bank", "active", 35, 140, 1, 0, 1, "2025-10-01", 25, 0, "covered"),
        (
            "Zeta freight",
            "Zeta Logistics",
            "active",
            25,
            150,
            1,
            0,
            1,
            "2026-03-01",
            30,
            0,
            "covered",
        ),
        ("Beta main", "Beta Travel", "active", 20, 100, 1, 1, 0, "2026-01-01", 20, 0, "covered"),
    )
    uplift = report_result(store, "rate_card_uplift_by_manager")
    assert uplift["alerts"] == 1
    expect_rows(
        uplift,
        "manager active_cards contracts clients avg_uplift_x100 max_uplift_pct "
        "min_uplift_pct high_uplift_cards card_share_bp",
        ("Maya", 3, 2, 2, 4333, 60, 20, 2, 6000),
        ("unassigned", 1, 1, 1, 3000, 30, 30, 0, 2000),
        ("Omar", 1, 1, 1, 2500, 25, 25, 0, 2000),
    )


def test_manager_expiry_load_and_contract_depth_exact(store, seeder):
    account_book(store, seeder)
    load = report_result(store, "manager_expiry_load", as_of=AS_OF)
    assert load["alerts"] == 1
    expect_rows(
        load,
        "manager live_contracts clients expiring_contracts past_end_contracts "
        "ending_within_90 uncovered_contracts seats seats_at_risk nearest_end",
        ("unassigned", 1, 1, 0, 1, 0, 0, 25, 25, "2026-05-31"),
        ("Omar", 2, 2, 0, 0, 0, 1, 50, 15, "2026-08-31"),
        ("Maya", 3, 2, 1, 0, 1, 1, 70, 10, "2026-06-20"),
    )
    depth = report_result(store, "client_contract_depth")
    assert depth["alerts"] == 4
    expect_rows(
        depth,
        "client status contracts live_contracts draft_contracts ended_contracts "
        "live_seats draft_seats first_start latest_end depth_state",
        ("Alpha Retail", "active", 2, 2, 0, 0, 50, 0, "2025-07-01", "2026-12-31", "multi_live"),
        ("Beta Travel", "active", 2, 1, 0, 1, 20, 0, "2025-01-01", "2027-03-31", "single_live"),
        ("Theta Bank", "active", 2, 1, 1, 0, 35, 5, "2025-10-01", "2026-09-30", "single_live"),
        ("Zeta Logistics", "active", 2, 1, 1, 0, 25, 30, "2026-03-01", "2027-06-14", "single_live"),
        ("Delta Energy", "prospect", 1, 0, 1, 0, 0, 8, "2026-07-01", "2026-09-30", "draft_only"),
        ("Epsilon Media", "churned", 1, 0, 0, 1, 0, 0, "2024-01-01", "2025-06-30", "ended_only"),
        ("Eta Foods", "prospect", 1, 0, 1, 0, 0, 6, "2026-08-01", "2026-10-31", "draft_only"),
        ("Gamma Health", "suspended", 1, 1, 0, 0, 15, 0, "2026-02-01", "2026-08-31", "single_live"),
    )


def test_invoice_cadence_and_credit_reason_mix_exact(store, seeder):
    account_book(store, seeder)
    cadence = report_result(store, "invoice_cadence_by_client")
    assert cadence["alerts"] == 2
    expect_rows(
        cadence,
        "client invoices contracts periods paid_invoices issued_invoices overdue_invoices "
        "draft_invoices latest_period_end earliest_open_due period_coverage_bp cadence_state",
        ("Alpha Retail", 6, 2, 5, 2, 2, 1, 1, "2026-05-31", "2026-04-15", 8333, "attention"),
        ("Beta Travel", 3, 2, 3, 2, 1, 0, 0, "2026-05-31", "2026-06-15", 10000, "current"),
        ("Gamma Health", 1, 1, 1, 0, 0, 1, 0, "2026-05-31", "2026-05-20", 10000, "attention"),
        ("Theta Bank", 1, 1, 1, 0, 1, 0, 0, "2026-05-31", "2026-06-15", 10000, "current"),
        ("Zeta Logistics", 1, 1, 1, 0, 1, 0, 0, "2026-03-31", "2026-04-15", 10000, "current"),
    )
    reasons = report_result(store, "credit_note_reason_mix")
    assert reasons["alerts"] == 1
    expect_rows(
        reasons,
        "reason notes clients invoices draft_notes issued_notes applied_notes void_notes "
        "total_cents applied_cents open_cents share_bp latest_issued_on",
        ("goodwill", 3, 2, 3, 0, 1, 1, 1, 2800, 1500, 1000, 5000, "2026-05-22"),
        ("service_failure", 2, 2, 2, 0, 1, 1, 0, 2500, 500, 2000, 3333, "2026-05-28"),
        ("billing_error", 1, 1, 1, 1, 0, 0, 0, 700, 0, 0, 1666, "2026-05-15"),
    )


def test_invoice_line_mix_and_seat_hour_intensity_exact(store, seeder):
    account_book(store, seeder)
    lines = report_result(store, "invoice_line_mix_by_client")
    assert lines["alerts"] == 1
    expect_rows(
        lines,
        "client lines open_lines void_lines descriptions invoices open_quantity "
        "open_amount_cents avg_open_quantity_x100 void_bp line_state",
        ("Alpha Retail", 4, 3, 1, 3, 2, 1050, 105000, 35000, 2500, "has_void"),
        ("Beta Travel", 3, 3, 0, 3, 1, 822, 82200, 27400, 0, "clean"),
        ("Theta Bank", 2, 2, 0, 2, 1, 95, 9500, 4750, 0, "clean"),
        ("Gamma Health", 1, 1, 0, 1, 1, 45, 4500, 4500, 0, "clean"),
    )
    intensity = report_result(store, "seat_hour_intensity_by_client")
    assert intensity["alerts"] == 2
    expect_rows(
        intensity,
        "client live_contracts seats service_hours hours_per_seat_x100 "
        "seats_per_contract_x100 peak_contract_intensity_x100 intensity_state",
        ("Zeta Logistics", 1, 25, 150, 600, 2500, 600, "high"),
        ("Gamma Health", 1, 15, 90, 600, 1500, 600, "high"),
        ("Beta Travel", 1, 20, 100, 500, 2000, 500, "standard"),
        ("Alpha Retail", 2, 50, 210, 420, 2500, 450, "lean"),
        ("Theta Bank", 1, 35, 140, 400, 3500, 400, "lean"),
    )


def test_assign_account_manager_and_refusals(store, seeder):
    book = account_book(store, seeder)
    zeta, alpha, epsilon = book["clients"][5], book["clients"][0], book["clients"][4]
    result = act(store, ASSIGN, client=zeta["code"], manager="Maya")
    assert result == {
        "client": zeta["code"],
        "status": "active",
        "previous_manager": None,
        "manager": "Maya",
        "live_contracts": 1,
        "seats": 25,
    }
    assert records.get_record(store, "client", zeta["code"])["account_manager"] == "Maya"
    for code, client, manager in (
        ("client_churned", epsilon, "Maya"),
        ("manager_unchanged", alpha, "Maya"),
        ("manager_blank", alpha, "  "),
    ):
        refuse_action(store, code, ASSIGN, client=client["code"], manager=manager)
    assert records.get_record(store, "client", alpha["code"])["account_manager"] == "Maya"
    assert records.get_record(store, "client", epsilon["code"])["account_manager"] == "Omar"


def test_activate_prospect_with_contract_and_refusals(store, seeder):
    book = account_book(store, seeder)
    delta, alpha = book["clients"][3], book["clients"][0]
    pilot = book["contracts"][5]
    result = act(store, ACTIVATE, client=delta["code"])
    assert result == {
        "client": delta["code"],
        "status": "active",
        "activated_contracts": [pilot["code"]],
        "seats": 8,
    }
    assert status_of(store, "client", delta["code"]) == "active"
    assert status_of(store, "contract", pilot["code"]) == "active"
    refuse_action(store, "client_not_prospect", ACTIVATE, client=alpha["code"])
    bare = put(
        store,
        seeder,
        "client",
        "prospect",
        name="Iota Solo",
        industry="retail",
        country="EG",
        account_manager=None,
        credit_limit=100000,
    )
    refuse_action(store, "client_no_draft_contract", ACTIVATE, client=bare["code"])
    assert status_of(store, "client", bare["code"]) == "prospect"
    assert status_of(store, "client", alpha["code"]) == "active"


def test_flag_expiring_contracts_and_refusals(store, seeder):
    book = account_book(store, seeder)
    theta, alpha, epsilon = book["clients"][7], book["clients"][0], book["clients"][4]
    core = book["contracts"][9]
    result = act(store, FLAG, client=theta["code"], as_of=AS_OF, window_days=180)
    assert result == {
        "client": theta["code"],
        "as_of": AS_OF,
        "window_days": 180,
        "until": "2026-11-28",
        "flagged_contracts": [core["code"]],
        "seats": 35,
    }
    assert status_of(store, "contract", core["code"]) == "expiring"
    for code, client, as_of, window in (
        ("client_not_live", epsilon, AS_OF, 90),
        ("window_out_of_range", alpha, AS_OF, 0),
        ("window_out_of_range", alpha, AS_OF, 181),
        ("no_contracts_in_window", alpha, AS_OF, 30),
        ("flag_bad_date", alpha, "not-a-date", 90),
    ):
        refuse_action(store, code, FLAG, client=client["code"], as_of=as_of, window_days=window)
    assert status_of(store, "contract", book["contracts"][0]["code"]) == "active"
    assert status_of(store, "contract", book["contracts"][1]["code"]) == "expiring"


def test_end_contract_cleanly_and_refusals(store, seeder):
    book = account_book(store, seeder)
    beta_main, beta_seasonal = book["contracts"][2], book["contracts"][3]
    for code, contract in (
        ("contract_open_invoices", beta_main),
        ("contract_not_live", beta_seasonal),
    ):
        refuse_action(store, code, END, contract=contract["code"], reason="exit")
    assert status_of(store, "contract", beta_main["code"]) == "active"
    kappa = put(
        store,
        seeder,
        "client",
        "active",
        name="Kappa Works",
        industry="retail",
        country="EG",
        account_manager="Maya",
        credit_limit=100000,
    )
    made = put(
        store,
        seeder,
        "contract",
        "active",
        client=kappa["id"],
        name="Kappa core",
        starts_on="2026-01-01",
        ends_on="2026-12-31",
        monthly_fee=50000,
        seat_commitment=12,
        service_hours=60,
    )
    card = put(
        store,
        seeder,
        "rate_card",
        "active",
        contract=made["id"],
        name="Kappa base",
        per_minute=20,
        per_ticket=500,
        after_hours_uplift=30,
        effective_from="2026-01-01",
    )
    draft_card = put(
        store,
        seeder,
        "rate_card",
        "draft",
        contract=made["id"],
        name="Kappa next",
        per_minute=22,
        per_ticket=550,
        after_hours_uplift=35,
        effective_from="2026-07-01",
    )
    draft_invoice = put(
        store,
        seeder,
        "client_invoice",
        "draft",
        contract=made["id"],
        period_start="2026-06-01",
        period_end="2026-06-30",
        subtotal=10000,
        tax=2000,
        total=12000,
        due_on="2026-07-15",
    )
    result = act(store, END, contract=made["code"], reason="mutual exit")
    assert result == {
        "contract": made["code"],
        "status": "ended",
        "superseded_cards": [card["code"], draft_card["code"]],
        "voided_draft_invoices": [draft_invoice["code"]],
        "seats_released": 12,
        "service_hours_released": 60,
    }
    assert status_of(store, "contract", made["code"]) == "ended"
    assert status_of(store, "rate_card", card["code"]) == "superseded"
    assert status_of(store, "rate_card", draft_card["code"]) == "superseded"
    assert status_of(store, "client_invoice", draft_invoice["code"]) == "void"


def test_churn_client_cleanly_and_refusals(store, seeder):
    book = account_book(store, seeder)
    delta, gamma, alpha, epsilon = (book["clients"][i] for i in (3, 2, 0, 4))
    pilot = book["contracts"][5]
    for code, client in (
        ("client_not_churnable", alpha),
        ("client_not_churnable", epsilon),
        ("client_has_live_contracts", gamma),
    ):
        refuse_action(store, code, CHURN, client=client["code"], reason="exit")
    assert status_of(store, "client", gamma["code"]) == "suspended"
    assert status_of(store, "contract", book["contracts"][4]["code"]) == "active"
    result = act(store, CHURN, client=delta["code"], reason="never started")
    assert result == {
        "client": delta["code"],
        "status": "churned",
        "previous_status": "prospect",
        "ended_draft_contracts": [pilot["code"]],
        "draft_seats_released": 8,
    }
    assert status_of(store, "client", delta["code"]) == "churned"
    assert status_of(store, "contract", pilot["code"]) == "ended"
    lambda_ = put(
        store,
        seeder,
        "client",
        "suspended",
        name="Lambda Labs",
        industry="media",
        country="EG",
        account_manager="Omar",
        credit_limit=100000,
    )
    made = put(
        store,
        seeder,
        "contract",
        "ended",
        client=lambda_["id"],
        name="Lambda old",
        starts_on="2025-01-01",
        ends_on="2025-12-31",
        monthly_fee=50000,
        seat_commitment=5,
        service_hours=20,
    )
    put(
        store,
        seeder,
        "client_invoice",
        "overdue",
        contract=made["id"],
        period_start="2025-12-01",
        period_end="2025-12-31",
        subtotal=10000,
        tax=2000,
        total=12000,
        due_on="2026-01-15",
    )
    refuse_action(store, "client_has_overdue", CHURN, client=lambda_["code"], reason="exit")
    assert status_of(store, "client", lambda_["code"]) == "suspended"


def test_churn_suspended_client_without_book(store, seeder):
    account_book(store, seeder)
    mu = put(
        store,
        seeder,
        "client",
        "suspended",
        name="Mu Studio",
        industry="media",
        country="AE",
        account_manager=None,
        credit_limit=100000,
    )
    result = act(store, CHURN, client=mu["code"], reason="closed")
    assert result == {
        "client": mu["code"],
        "status": "churned",
        "previous_status": "suspended",
        "ended_draft_contracts": [],
        "draft_seats_released": 0,
    }
    assert status_of(store, "client", mu["code"]) == "churned"
