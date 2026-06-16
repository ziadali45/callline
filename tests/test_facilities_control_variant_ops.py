"""Control variant literal scenario tables for the facilities group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "site",
        "site_choice_mix_control",
        "status records choices_declared",
        (("active", 2, 0), ("planned", 3, 0)),
    ),
    (
        "site",
        "site_numeric_span_control",
        (
            "status records total_capacity_seats span_capacity_seats "
            "zero_capacity_seats missing_capacity_seats"
        ),
        (("active", 2, 2, 0, 0, 0), ("planned", 3, 3, 0, 0, 0)),
    ),
    (
        "site",
        "site_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("planned", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "site",
        "site_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 2, 2, 0, 6, 6, 0), ("planned", 3, 3, 0, 6, 6, 0)),
    ),
    (
        "site",
        "site_ref_status_mix_control",
        "status records refs_declared",
        (("active", 2, 0), ("planned", 3, 0)),
    ),
    (
        "site",
        "site_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 2, 2, 0, 0, 0, 0), ("planned", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "workstation",
        "workstation_choice_mix_control",
        "status records choices_declared",
        (("assigned", 2, 0), ("available", 3, 0)),
    ),
    (
        "workstation",
        "workstation_numeric_span_control",
        "status records",
        (("assigned", 2), ("available", 3)),
    ),
    (
        "workstation",
        "workstation_date_window_control",
        "status records dated_fields",
        (("assigned", 2, 0), ("available", 3, 0)),
    ),
    (
        "workstation",
        "workstation_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("assigned", 2, 2, 0, 1, 1, 0), ("available", 3, 3, 0, 1, 1, 0)),
    ),
    (
        "workstation",
        "workstation_ref_status_mix_control",
        "status site_status records targets",
        (("assigned", "planned", 2, 2), ("available", "planned", 3, 3)),
    ),
    (
        "workstation",
        "workstation_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("assigned", 2, 2, 0, 0, 0, 0), ("available", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_choice_mix_control",
        "status records choices_declared",
        (("in_stock", 3, 0), ("issued", 2, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_numeric_span_control",
        "status records total_cost span_cost zero_cost missing_cost",
        (("in_stock", 3, 30000, 0, 0, 0), ("issued", 2, 20000, 0, 0, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("in_stock", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("issued", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "headset_asset",
        "headset_asset_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("in_stock", 3, 3, 0, 8, 8, 0), ("issued", 2, 2, 0, 8, 8, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_ref_status_mix_control",
        "status agent_status records targets",
        (("in_stock", None, 3, 0), ("issued", None, 2, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("in_stock", 3, 3, 0, 0, 0, 0), ("issued", 2, 2, 0, 0, 0, 0)),
    ),
    (
        "software_license",
        "software_license_choice_mix_control",
        "status records choices_declared",
        (("active", 3, 0), ("expiring", 2, 0)),
    ),
    (
        "software_license",
        "software_license_numeric_span_control",
        (
            "status records total_seats span_seats zero_seats missing_seats "
            "total_annual_cost span_annual_cost zero_annual_cost "
            "missing_annual_cost"
        ),
        (("active", 3, 3, 0, 0, 0, 30000, 0, 0, 0), ("expiring", 2, 2, 0, 0, 0, 20000, 0, 0, 0)),
    ),
    (
        "software_license",
        "software_license_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("expiring", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "software_license",
        "software_license_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 3, 3, 0, 9, 9, 0), ("expiring", 2, 2, 0, 9, 9, 0)),
    ),
    (
        "software_license",
        "software_license_ref_status_mix_control",
        "status vendor_status records targets",
        (("active", None, 3, 0), ("expiring", None, 2, 0)),
    ),
    (
        "software_license",
        "software_license_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 3, 3, 0, 0, 0, 0), ("expiring", 2, 2, 0, 0, 0, 0)),
    ),
    (
        "vendor",
        "vendor_choice_mix_control",
        "status records choices_declared",
        (("active", 2, 0), ("prospect", 3, 0)),
    ),
    (
        "vendor",
        "vendor_numeric_span_control",
        (
            "status records total_payment_terms_days "
            "span_payment_terms_days zero_payment_terms_days "
            "missing_payment_terms_days"
        ),
        (("active", 2, 2, 0, 0, 0), ("prospect", 3, 3, 0, 0, 0)),
    ),
    (
        "vendor",
        "vendor_date_window_control",
        "status records dated_fields",
        (("active", 2, 0), ("prospect", 3, 0)),
    ),
    (
        "vendor",
        "vendor_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 2, 2, 0, 6, 6, 0), ("prospect", 3, 3, 0, 6, 6, 0)),
    ),
    (
        "vendor",
        "vendor_ref_status_mix_control",
        "status records refs_declared",
        (("active", 2, 0), ("prospect", 3, 0)),
    ),
    (
        "vendor",
        "vendor_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 2, 2, 0, 0, 0, 0), ("prospect", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "purchase_order",
        "purchase_order_choice_mix_control",
        "status records choices_declared",
        (("approved", 2, 0), ("draft", 3, 0)),
    ),
    (
        "purchase_order",
        "purchase_order_numeric_span_control",
        "status records total_amount span_amount zero_amount missing_amount",
        (("approved", 2, 20000, 0, 0, 0), ("draft", 3, 30000, 0, 0, 0)),
    ),
    (
        "purchase_order",
        "purchase_order_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("approved", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("draft", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "purchase_order",
        "purchase_order_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 2, 2, 0, 1, 1, 0), ("draft", 3, 3, 0, 1, 1, 0)),
    ),
    (
        "purchase_order",
        "purchase_order_ref_status_mix_control",
        "status vendor_status records targets",
        (("approved", "prospect", 2, 2), ("draft", "prospect", 3, 3)),
    ),
    (
        "purchase_order",
        "purchase_order_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 2, 2, 0, 0, 0, 0), ("draft", 3, 3, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, True, case)
