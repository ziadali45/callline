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
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
