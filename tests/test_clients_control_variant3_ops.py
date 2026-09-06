"""Control variant3 literal scenario tables for the clients group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "client",
        "client_choice_mix_control",
        "status records choices_declared",
        (("active", 4, 0), ("prospect", 5, 0)),
    ),
    (
        "client",
        "client_numeric_span_control",
        (
            "status records total_credit_limit span_credit_limit "
            "zero_credit_limit missing_credit_limit"
        ),
        (("active", 4, 40000, 0, 0, 0), ("prospect", 5, 50000, 0, 0, 0)),
    ),
    (
        "client",
        "client_date_window_control",
        "status records dated_fields",
        (("active", 4, 0), ("prospect", 5, 0)),
    ),
    (
        "client",
        "client_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 4, 4, 0, 6, 6, 0), ("prospect", 5, 5, 0, 6, 6, 0)),
    ),
    (
        "client",
        "client_ref_status_mix_control",
        "status records refs_declared",
        (("active", 4, 0), ("prospect", 5, 0)),
    ),
    (
        "client",
        "client_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 4, 4, 0, 0, 0, 0), ("prospect", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "contract",
        "contract_choice_mix_control",
        "status records choices_declared",
        (("active", 4, 0), ("draft", 5, 0)),
    ),
    (
        "contract",
        "contract_numeric_span_control",
        (
            "status records total_monthly_fee span_monthly_fee "
            "zero_monthly_fee missing_monthly_fee total_seat_commitment "
            "span_seat_commitment zero_seat_commitment "
            "missing_seat_commitment total_service_hours span_service_hours "
            "zero_service_hours missing_service_hours"
        ),
        (
            ("active", 4, 40000, 0, 0, 0, 4, 0, 0, 0, 4, 0, 0, 0),
            ("draft", 5, 50000, 0, 0, 0, 5, 0, 0, 0, 5, 0, 0, 0),
        ),
    ),
    (
        "contract",
        "contract_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 4, 4, 0, 0, 0, 0, "2026-01-01", "2026-01-01"),
            ("draft", 5, 5, 0, 0, 0, 0, "2026-01-01", "2026-01-01"),
        ),
    ),
    (
        "contract",
        "contract_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 4, 4, 0, 7, 7, 0), ("draft", 5, 5, 0, 6, 6, 0)),
    ),
    (
        "contract",
        "contract_ref_status_mix_control",
        "status client_status records targets",
        (("active", "prospect", 4, 4), ("draft", "prospect", 5, 5)),
    ),
    (
        "contract",
        "contract_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 4, 4, 0, 0, 0, 0), ("draft", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "rate_card",
        "rate_card_choice_mix_control",
        "status records choices_declared",
        (("active", 4, 0), ("draft", 5, 0)),
    ),
    (
        "rate_card",
        "rate_card_numeric_span_control",
        (
            "status records total_per_minute span_per_minute "
            "zero_per_minute missing_per_minute total_per_ticket "
            "span_per_ticket zero_per_ticket missing_per_ticket "
            "total_after_hours_uplift span_after_hours_uplift "
            "zero_after_hours_uplift missing_after_hours_uplift"
        ),
        (
            ("active", 4, 40000, 0, 0, 0, 40000, 0, 0, 0, 4, 0, 0, 0),
            ("draft", 5, 50000, 0, 0, 0, 50000, 0, 0, 0, 5, 0, 0, 0),
        ),
    ),
    (
        "rate_card",
        "rate_card_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 4, 0, 0, 0, 4, 0, "2026-06-01", "2026-06-01"),
            ("draft", 5, 0, 0, 0, 5, 0, "2026-06-01", "2026-06-01"),
        ),
    ),
    (
        "rate_card",
        "rate_card_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 4, 4, 0, 7, 7, 0), ("draft", 5, 5, 0, 6, 7, 0)),
    ),
    (
        "rate_card",
        "rate_card_ref_status_mix_control",
        "status contract_status records targets",
        (("active", "draft", 4, 4), ("draft", "draft", 5, 5)),
    ),
    (
        "rate_card",
        "rate_card_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 4, 4, 0, 0, 0, 0), ("draft", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "client_invoice",
        "client_invoice_choice_mix_control",
        "status records choices_declared",
        (("draft", 5, 0), ("issued", 4, 0)),
    ),
    (
        "client_invoice",
        "client_invoice_numeric_span_control",
        (
            "status records total_subtotal span_subtotal zero_subtotal "
            "missing_subtotal total_tax span_tax zero_tax missing_tax "
            "total_total span_total zero_total missing_total"
        ),
        (
            ("draft", 5, 50000, 0, 0, 0, 10000, 0, 0, 0, 60000, 0, 0, 0),
            ("issued", 4, 40000, 0, 0, 0, 8000, 0, 0, 0, 48000, 0, 0, 0),
        ),
    ),
    (
        "client_invoice",
        "client_invoice_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("draft", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("issued", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "client_invoice",
        "client_invoice_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 5, 5, 0, 1, 1, 0), ("issued", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "client_invoice",
        "client_invoice_ref_status_mix_control",
        "status contract_status records targets",
        (("draft", "draft", 5, 5), ("issued", "draft", 4, 4)),
    ),
    (
        "client_invoice",
        "client_invoice_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 5, 5, 0, 0, 0, 0), ("issued", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "invoice_line",
        "invoice_line_choice_mix_control",
        "status records choices_declared",
        (("open", 5, 0), ("void", 4, 0)),
    ),
    (
        "invoice_line",
        "invoice_line_numeric_span_control",
        (
            "status records total_quantity span_quantity zero_quantity "
            "missing_quantity total_unit_price span_unit_price "
            "zero_unit_price missing_unit_price total_amount span_amount "
            "zero_amount missing_amount"
        ),
        (
            ("open", 5, 10, 0, 0, 0, 25000, 0, 0, 0, 50000, 0, 0, 0),
            ("void", 4, 8, 0, 0, 0, 20000, 0, 0, 0, 40000, 0, 0, 0),
        ),
    ),
    (
        "invoice_line",
        "invoice_line_date_window_control",
        "status records dated_fields",
        (("open", 5, 0), ("void", 4, 0)),
    ),
    (
        "invoice_line",
        "invoice_line_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("open", 5, 5, 0, 1, 1, 0), ("void", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "invoice_line",
        "invoice_line_ref_status_mix_control",
        "status invoice_status records targets",
        (("open", "draft", 5, 5), ("void", "draft", 4, 4)),
    ),
    (
        "invoice_line",
        "invoice_line_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("open", 5, 5, 0, 0, 0, 0), ("void", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "credit_note",
        "credit_note_choice_mix_control",
        "status records choices_declared",
        (("draft", 5, 0), ("issued", 4, 0)),
    ),
    (
        "credit_note",
        "credit_note_numeric_span_control",
        "status records total_amount span_amount zero_amount missing_amount",
        (("draft", 5, 5000, 0, 0, 0), ("issued", 4, 4000, 0, 0, 0)),
    ),
    (
        "credit_note",
        "credit_note_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("draft", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("issued", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "credit_note",
        "credit_note_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 5, 5, 0, 1, 1, 0), ("issued", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "credit_note",
        "credit_note_ref_status_mix_control",
        "status invoice_status records targets",
        (("draft", "draft", 5, 5), ("issued", "draft", 4, 4)),
    ),
    (
        "credit_note",
        "credit_note_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 5, 5, 0, 0, 0, 0), ("issued", 4, 4, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
