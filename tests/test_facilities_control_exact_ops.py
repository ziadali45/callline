"""Control exact literal scenario tables for the facilities group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "site",
        "site_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 1, 0), ("planned", 2, 0)),
        0,
    ),
    (
        "site",
        "site_numeric_span_control",
        {},
        (
            "status records total_capacity_seats span_capacity_seats "
            "zero_capacity_seats missing_capacity_seats"
        ),
        (("active", 1, 1, 0, 0, 0), ("planned", 2, 2, 0, 0, 0)),
        0,
    ),
    (
        "site",
        "site_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("active", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("planned", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "site",
        "site_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 1, 1, 0, 6, 6, 0), ("planned", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "site",
        "site_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("active", 1, 0), ("planned", 2, 0)),
        0,
    ),
    (
        "site",
        "site_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 1, 1, 0, 0, 0, 0), ("planned", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "workstation",
        "workstation_choice_mix_control",
        {},
        "status records choices_declared",
        (("assigned", 1, 0), ("available", 2, 0)),
        0,
    ),
    (
        "workstation",
        "workstation_numeric_span_control",
        {},
        "status records",
        (("assigned", 1), ("available", 2)),
        0,
    ),
    (
        "workstation",
        "workstation_date_window_control",
        {},
        "status records dated_fields",
        (("assigned", 1, 0), ("available", 2, 0)),
        0,
    ),
    (
        "workstation",
        "workstation_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("assigned", 1, 1, 0, 1, 1, 0), ("available", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "workstation",
        "workstation_ref_status_mix_control",
        {},
        "status site_status records targets",
        (("assigned", "planned", 1, 1), ("available", "planned", 2, 2)),
        0,
    ),
    (
        "workstation",
        "workstation_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("assigned", 1, 1, 0, 0, 0, 0), ("available", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "headset_asset",
        "headset_asset_choice_mix_control",
        {},
        "status records choices_declared",
        (("in_stock", 2, 0), ("issued", 1, 0)),
        0,
    ),
    (
        "headset_asset",
        "headset_asset_numeric_span_control",
        {},
        "status records total_cost span_cost zero_cost missing_cost",
        (("in_stock", 2, 20000, 0, 0, 0), ("issued", 1, 10000, 0, 0, 0)),
        0,
    ),
    (
        "headset_asset",
        "headset_asset_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("in_stock", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("issued", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "headset_asset",
        "headset_asset_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("in_stock", 2, 2, 0, 8, 8, 0), ("issued", 1, 1, 0, 8, 8, 0)),
        0,
    ),
    (
        "headset_asset",
        "headset_asset_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("in_stock", None, 2, 0), ("issued", None, 1, 0)),
        0,
    ),
    (
        "headset_asset",
        "headset_asset_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("in_stock", 2, 2, 0, 0, 0, 0), ("issued", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "software_license",
        "software_license_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 2, 0), ("expiring", 1, 0)),
        0,
    ),
    (
        "software_license",
        "software_license_numeric_span_control",
        {},
        (
            "status records total_seats span_seats zero_seats missing_seats "
            "total_annual_cost span_annual_cost zero_annual_cost "
            "missing_annual_cost"
        ),
        (("active", 2, 2, 0, 0, 0, 20000, 0, 0, 0), ("expiring", 1, 1, 0, 0, 0, 10000, 0, 0, 0)),
        0,
    ),
    (
        "software_license",
        "software_license_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("active", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("expiring", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "software_license",
        "software_license_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 2, 2, 0, 9, 9, 0), ("expiring", 1, 1, 0, 9, 9, 0)),
        0,
    ),
    (
        "software_license",
        "software_license_ref_status_mix_control",
        {},
        "status vendor_status records targets",
        (("active", None, 2, 0), ("expiring", None, 1, 0)),
        0,
    ),
    (
        "software_license",
        "software_license_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 2, 2, 0, 0, 0, 0), ("expiring", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "vendor",
        "vendor_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 1, 0), ("prospect", 2, 0)),
        0,
    ),
    (
        "vendor",
        "vendor_numeric_span_control",
        {},
        (
            "status records total_payment_terms_days span_payment_terms_days "
            "zero_payment_terms_days missing_payment_terms_days"
        ),
        (("active", 1, 1, 0, 0, 0), ("prospect", 2, 2, 0, 0, 0)),
        0,
    ),
    (
        "vendor",
        "vendor_date_window_control",
        {},
        "status records dated_fields",
        (("active", 1, 0), ("prospect", 2, 0)),
        0,
    ),
    (
        "vendor",
        "vendor_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 1, 1, 0, 6, 6, 0), ("prospect", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "vendor",
        "vendor_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("active", 1, 0), ("prospect", 2, 0)),
        0,
    ),
    (
        "vendor",
        "vendor_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 1, 1, 0, 0, 0, 0), ("prospect", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "purchase_order",
        "purchase_order_choice_mix_control",
        {},
        "status records choices_declared",
        (("approved", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "purchase_order",
        "purchase_order_numeric_span_control",
        {},
        "status records total_amount span_amount zero_amount missing_amount",
        (("approved", 1, 10000, 0, 0, 0), ("draft", 2, 20000, 0, 0, 0)),
        0,
    ),
    (
        "purchase_order",
        "purchase_order_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("approved", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("draft", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "purchase_order",
        "purchase_order_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("approved", 1, 1, 0, 1, 1, 0), ("draft", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "purchase_order",
        "purchase_order_ref_status_mix_control",
        {},
        "status vendor_status records targets",
        (("approved", "prospect", 1, 1), ("draft", "prospect", 2, 2)),
        0,
    ),
    (
        "purchase_order",
        "purchase_order_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("approved", 1, 1, 0, 0, 0, 0), ("draft", 2, 2, 0, 0, 0, 0)),
        0,
    ),
]


def seed_control_exact(store, seeder, entity):
    notes = ("alpha note", "beta", "")
    records = [seeder.seed(entity, notes=note) for note in notes]
    targets = list(ENTITIES[entity].transitions.get(records[0]["status"], ()))
    if targets:
        move_record(store, entity, records[2], targets[0])
        pass
    return records


@pytest.mark.parametrize("entity,name,params,columns,rows,alerts", CASES)
def test_control_exact_literal(
    store, seeder, monkeypatch, entity, name, params, columns, rows, alerts
):
    pin_clock(monkeypatch, PINNED)
    seed_control_exact(store, seeder, entity)
    result = report_result(store, name, **params)
    expect_rows(result, columns, *rows)
    assert result["alerts"] == alerts
