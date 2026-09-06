"""Control variant2 literal scenario tables for the facilities group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "site",
        "site_choice_mix_control",
        "status records choices_declared",
        (("active", 3, 0), ("planned", 4, 0)),
    ),
    (
        "site",
        "site_numeric_span_control",
        (
            "status records total_capacity_seats span_capacity_seats "
            "zero_capacity_seats missing_capacity_seats"
        ),
        (("active", 3, 3, 0, 0, 0), ("planned", 4, 4, 0, 0, 0)),
    ),
    (
        "site",
        "site_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("planned", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "site",
        "site_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 3, 3, 0, 6, 6, 0), ("planned", 4, 4, 0, 6, 6, 0)),
    ),
    (
        "site",
        "site_ref_status_mix_control",
        "status records refs_declared",
        (("active", 3, 0), ("planned", 4, 0)),
    ),
    (
        "site",
        "site_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 3, 3, 0, 0, 0, 0), ("planned", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "workstation",
        "workstation_choice_mix_control",
        "status records choices_declared",
        (("assigned", 3, 0), ("available", 4, 0)),
    ),
    (
        "workstation",
        "workstation_numeric_span_control",
        "status records",
        (("assigned", 3), ("available", 4)),
    ),
    (
        "workstation",
        "workstation_date_window_control",
        "status records dated_fields",
        (("assigned", 3, 0), ("available", 4, 0)),
    ),
    (
        "workstation",
        "workstation_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("assigned", 3, 3, 0, 1, 1, 0), ("available", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "workstation",
        "workstation_ref_status_mix_control",
        "status site_status records targets",
        (("assigned", "planned", 3, 3), ("available", "planned", 4, 4)),
    ),
    (
        "workstation",
        "workstation_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("assigned", 3, 3, 0, 0, 0, 0), ("available", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_choice_mix_control",
        "status records choices_declared",
        (("in_stock", 4, 0), ("issued", 3, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_numeric_span_control",
        "status records total_cost span_cost zero_cost missing_cost",
        (("in_stock", 4, 40000, 0, 0, 0), ("issued", 3, 30000, 0, 0, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("in_stock", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("issued", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "headset_asset",
        "headset_asset_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("in_stock", 4, 4, 0, 8, 8, 0), ("issued", 3, 3, 0, 8, 8, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_ref_status_mix_control",
        "status agent_status records targets",
        (("in_stock", None, 4, 0), ("issued", None, 3, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("in_stock", 4, 4, 0, 0, 0, 0), ("issued", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "software_license",
        "software_license_choice_mix_control",
        "status records choices_declared",
        (("active", 4, 0), ("expiring", 3, 0)),
    ),
    (
        "software_license",
        "software_license_numeric_span_control",
        (
            "status records total_seats span_seats zero_seats missing_seats "
            "total_annual_cost span_annual_cost zero_annual_cost "
            "missing_annual_cost"
        ),
        (("active", 4, 4, 0, 0, 0, 40000, 0, 0, 0), ("expiring", 3, 3, 0, 0, 0, 30000, 0, 0, 0)),
    ),
    (
        "software_license",
        "software_license_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("expiring", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "software_license",
        "software_license_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 4, 4, 0, 9, 9, 0), ("expiring", 3, 3, 0, 9, 9, 0)),
    ),
    (
        "software_license",
        "software_license_ref_status_mix_control",
        "status vendor_status records targets",
        (("active", None, 4, 0), ("expiring", None, 3, 0)),
    ),
    (
        "software_license",
        "software_license_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 4, 4, 0, 0, 0, 0), ("expiring", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "vendor",
        "vendor_choice_mix_control",
        "status records choices_declared",
        (("active", 3, 0), ("prospect", 4, 0)),
    ),
    (
        "vendor",
        "vendor_numeric_span_control",
        (
            "status records total_payment_terms_days "
            "span_payment_terms_days zero_payment_terms_days "
            "missing_payment_terms_days"
        ),
        (("active", 3, 3, 0, 0, 0), ("prospect", 4, 4, 0, 0, 0)),
    ),
    (
        "vendor",
        "vendor_date_window_control",
        "status records dated_fields",
        (("active", 3, 0), ("prospect", 4, 0)),
    ),
    (
        "vendor",
        "vendor_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 3, 3, 0, 6, 6, 0), ("prospect", 4, 4, 0, 6, 6, 0)),
    ),
    (
        "vendor",
        "vendor_ref_status_mix_control",
        "status records refs_declared",
        (("active", 3, 0), ("prospect", 4, 0)),
    ),
    (
        "vendor",
        "vendor_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 3, 3, 0, 0, 0, 0), ("prospect", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "purchase_order",
        "purchase_order_choice_mix_control",
        "status records choices_declared",
        (("approved", 3, 0), ("draft", 4, 0)),
    ),
    (
        "purchase_order",
        "purchase_order_numeric_span_control",
        "status records total_amount span_amount zero_amount missing_amount",
        (("approved", 3, 30000, 0, 0, 0), ("draft", 4, 40000, 0, 0, 0)),
    ),
    (
        "purchase_order",
        "purchase_order_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("approved", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("draft", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "purchase_order",
        "purchase_order_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 3, 3, 0, 1, 1, 0), ("draft", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "purchase_order",
        "purchase_order_ref_status_mix_control",
        "status vendor_status records targets",
        (("approved", "prospect", 3, 3), ("draft", "prospect", 4, 4)),
    ),
    (
        "purchase_order",
        "purchase_order_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 3, 3, 0, 0, 0, 0), ("draft", 4, 4, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant2_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 2, case)
