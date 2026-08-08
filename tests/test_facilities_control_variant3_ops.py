"""Control variant3 literal scenario tables for the facilities group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "site",
        "site_choice_mix_control",
        "status records choices_declared",
        (("active", 4, 0), ("planned", 5, 0)),
    ),
    (
        "site",
        "site_numeric_span_control",
        (
            "status records total_capacity_seats span_capacity_seats "
            "zero_capacity_seats missing_capacity_seats"
        ),
        (("active", 4, 4, 0, 0, 0), ("planned", 5, 5, 0, 0, 0)),
    ),
    (
        "site",
        "site_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("planned", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "site",
        "site_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 4, 4, 0, 6, 6, 0), ("planned", 5, 5, 0, 6, 6, 0)),
    ),
    (
        "site",
        "site_ref_status_mix_control",
        "status records refs_declared",
        (("active", 4, 0), ("planned", 5, 0)),
    ),
    (
        "site",
        "site_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 4, 4, 0, 0, 0, 0), ("planned", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "workstation",
        "workstation_choice_mix_control",
        "status records choices_declared",
        (("assigned", 4, 0), ("available", 5, 0)),
    ),
    (
        "workstation",
        "workstation_numeric_span_control",
        "status records",
        (("assigned", 4), ("available", 5)),
    ),
    (
        "workstation",
        "workstation_date_window_control",
        "status records dated_fields",
        (("assigned", 4, 0), ("available", 5, 0)),
    ),
    (
        "workstation",
        "workstation_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("assigned", 4, 4, 0, 1, 1, 0), ("available", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "workstation",
        "workstation_ref_status_mix_control",
        "status site_status records targets",
        (("assigned", "planned", 4, 4), ("available", "planned", 5, 5)),
    ),
    (
        "workstation",
        "workstation_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("assigned", 4, 4, 0, 0, 0, 0), ("available", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_choice_mix_control",
        "status records choices_declared",
        (("in_stock", 5, 0), ("issued", 4, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_numeric_span_control",
        "status records total_cost span_cost zero_cost missing_cost",
        (("in_stock", 5, 50000, 0, 0, 0), ("issued", 4, 40000, 0, 0, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("in_stock", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("issued", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "headset_asset",
        "headset_asset_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("in_stock", 5, 5, 0, 8, 8, 0), ("issued", 4, 4, 0, 8, 8, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_ref_status_mix_control",
        "status agent_status records targets",
        (("in_stock", None, 5, 0), ("issued", None, 4, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("in_stock", 5, 5, 0, 0, 0, 0), ("issued", 4, 4, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
