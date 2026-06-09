"""Control variant literal scenario tables for the clients group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "client",
        "client_choice_mix_control",
        "status records choices_declared",
        (("active", 2, 0), ("prospect", 3, 0)),
    ),
    (
        "client",
        "client_numeric_span_control",
        (
            "status records total_credit_limit span_credit_limit "
            "zero_credit_limit missing_credit_limit"
        ),
        (("active", 2, 20000, 0, 0, 0), ("prospect", 3, 30000, 0, 0, 0)),
    ),
    (
        "client",
        "client_date_window_control",
        "status records dated_fields",
        (("active", 2, 0), ("prospect", 3, 0)),
    ),
    (
        "client",
        "client_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 2, 2, 0, 6, 6, 0), ("prospect", 3, 3, 0, 6, 6, 0)),
    ),
    (
        "client",
        "client_ref_status_mix_control",
        "status records refs_declared",
        (("active", 2, 0), ("prospect", 3, 0)),
    ),
    (
        "client",
        "client_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 2, 2, 0, 0, 0, 0), ("prospect", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "contract",
        "contract_choice_mix_control",
        "status records choices_declared",
        (("active", 2, 0), ("draft", 3, 0)),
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
            ("active", 2, 20000, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0),
            ("draft", 3, 30000, 0, 0, 0, 3, 0, 0, 0, 3, 0, 0, 0),
        ),
    ),
    (
        "contract",
        "contract_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 2, 2, 0, 0, 0, 0, "2026-01-01", "2026-01-01"),
            ("draft", 3, 3, 0, 0, 0, 0, "2026-01-01", "2026-01-01"),
        ),
    ),
    (
        "contract",
        "contract_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 2, 2, 0, 6, 6, 0), ("draft", 3, 3, 0, 6, 6, 0)),
    ),
    (
        "contract",
        "contract_ref_status_mix_control",
        "status client_status records targets",
        (("active", "prospect", 2, 2), ("draft", "prospect", 3, 3)),
    ),
    (
        "contract",
        "contract_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 2, 2, 0, 0, 0, 0), ("draft", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "rate_card",
        "rate_card_choice_mix_control",
        "status records choices_declared",
        (("active", 2, 0), ("draft", 3, 0)),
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
            ("active", 2, 20000, 0, 0, 0, 20000, 0, 0, 0, 2, 0, 0, 0),
            ("draft", 3, 30000, 0, 0, 0, 30000, 0, 0, 0, 3, 0, 0, 0),
        ),
    ),
    (
        "rate_card",
        "rate_card_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 2, 0, 0, 0, 2, 0, "2026-06-01", "2026-06-01"),
            ("draft", 3, 0, 0, 0, 3, 0, "2026-06-01", "2026-06-01"),
        ),
    ),
    (
        "rate_card",
        "rate_card_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 2, 2, 0, 7, 7, 0), ("draft", 3, 3, 0, 6, 6, 0)),
    ),
    (
        "rate_card",
        "rate_card_ref_status_mix_control",
        "status contract_status records targets",
        (("active", "draft", 2, 2), ("draft", "draft", 3, 3)),
    ),
    (
        "rate_card",
        "rate_card_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 2, 2, 0, 0, 0, 0), ("draft", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "client_invoice",
        "client_invoice_choice_mix_control",
        "status records choices_declared",
        (("draft", 3, 0), ("issued", 2, 0)),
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
            ("draft", 3, 30000, 0, 0, 0, 6000, 0, 0, 0, 36000, 0, 0, 0),
            ("issued", 2, 20000, 0, 0, 0, 4000, 0, 0, 0, 24000, 0, 0, 0),
        ),
    ),
    (
        "client_invoice",
        "client_invoice_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("draft", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("issued", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "client_invoice",
        "client_invoice_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 3, 3, 0, 1, 1, 0), ("issued", 2, 2, 0, 1, 1, 0)),
    ),
    (
        "client_invoice",
        "client_invoice_ref_status_mix_control",
        "status contract_status records targets",
        (("draft", "draft", 3, 3), ("issued", "draft", 2, 2)),
    ),
    (
        "client_invoice",
        "client_invoice_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 3, 3, 0, 0, 0, 0), ("issued", 2, 2, 0, 0, 0, 0)),
    ),
    (
        "invoice_line",
        "invoice_line_choice_mix_control",
        "status records choices_declared",
        (("open", 3, 0), ("void", 2, 0)),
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
            ("open", 3, 6, 0, 0, 0, 15000, 0, 0, 0, 30000, 0, 0, 0),
            ("void", 2, 4, 0, 0, 0, 10000, 0, 0, 0, 20000, 0, 0, 0),
        ),
    ),
    (
        "invoice_line",
        "invoice_line_date_window_control",
        "status records dated_fields",
        (("open", 3, 0), ("void", 2, 0)),
    ),
    (
        "invoice_line",
        "invoice_line_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("open", 3, 3, 0, 1, 1, 0), ("void", 2, 2, 0, 1, 1, 0)),
    ),
    (
        "invoice_line",
        "invoice_line_ref_status_mix_control",
        "status invoice_status records targets",
        (("open", "draft", 3, 3), ("void", "draft", 2, 2)),
    ),
    (
        "invoice_line",
        "invoice_line_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("open", 3, 3, 0, 0, 0, 0), ("void", 2, 2, 0, 0, 0, 0)),
    ),
    (
        "credit_note",
        "credit_note_choice_mix_control",
        "status records choices_declared",
        (("draft", 3, 0), ("issued", 2, 0)),
    ),
    (
        "credit_note",
        "credit_note_numeric_span_control",
        "status records total_amount span_amount zero_amount missing_amount",
        (("draft", 3, 3000, 0, 0, 0), ("issued", 2, 2000, 0, 0, 0)),
    ),
    (
        "credit_note",
        "credit_note_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("draft", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("issued", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "credit_note",
        "credit_note_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 3, 3, 0, 1, 1, 0), ("issued", 2, 2, 0, 1, 1, 0)),
    ),
    (
        "credit_note",
        "credit_note_ref_status_mix_control",
        "status invoice_status records targets",
        (("draft", "draft", 3, 3), ("issued", "draft", 2, 2)),
    ),
    (
        "credit_note",
        "credit_note_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 3, 3, 0, 0, 0, 0), ("issued", 2, 2, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, True, case)
