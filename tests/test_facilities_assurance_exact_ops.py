"""Assurance exact literal scenario tables for the facilities group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "site",
        "site_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 1, 1, 0, "SIT-0003", "SIT-0003", 1, 0),
            ("planned", 2, 2, 0, "SIT-0001", "SIT-0002", 0, 2),
        ),
        0,
    ),
    (
        "site",
        "site_field_coverage_assurance",
        {},
        (
            "status records filled_name filled_city filled_country "
            "filled_capacity_seats filled_opened_on"
        ),
        (("active", 1, 1, 1, 1, 1, 1), ("planned", 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "site",
        "site_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("active", 1, 0), ("planned", 2, 0)),
        0,
    ),
    (
        "site",
        "site_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("planned", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "workstation",
        "workstation_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("assigned", 1, 1, 0, "WKS-0003", "WKS-0003", 1, 0),
            ("available", 2, 2, 0, "WKS-0001", "WKS-0002", 0, 2),
        ),
        0,
    ),
    (
        "workstation",
        "workstation_field_coverage_assurance",
        {},
        "status records filled_site filled_label filled_agent filled_floor",
        (("assigned", 1, 1, 1, 0, 0), ("available", 2, 2, 2, 0, 0)),
        0,
    ),
    (
        "workstation",
        "workstation_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_site unlinked_site targets_site "
            "linked_agent unlinked_agent targets_agent"
        ),
        (("assigned", 1, 2, 1, 0, 1, 0, 1, 0), ("available", 2, 2, 2, 0, 2, 0, 2, 0)),
        0,
    ),
    (
        "workstation",
        "workstation_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "assigned",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "available",
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
    (
        "headset_asset",
        "headset_asset_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("in_stock", 2, 2, 0, "HED-0001", "HED-0002", 0, 2),
            ("issued", 1, 1, 0, "HED-0003", "HED-0003", 1, 0),
        ),
        0,
    ),
    (
        "headset_asset",
        "headset_asset_field_coverage_assurance",
        {},
        "status records filled_serial filled_model filled_agent filled_purchased_on filled_cost",
        (("in_stock", 2, 2, 2, 0, 2, 2), ("issued", 1, 1, 1, 0, 1, 1)),
        0,
    ),
    (
        "headset_asset",
        "headset_asset_ref_integrity_assurance",
        {},
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("in_stock", 2, 1, 0, 2, 0), ("issued", 1, 1, 0, 1, 0)),
        0,
    ),
    (
        "headset_asset",
        "headset_asset_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "in_stock",
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("issued", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "software_license",
        "software_license_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 2, 2, 0, "LIC-0001", "LIC-0002", 0, 2),
            ("expiring", 1, 1, 0, "LIC-0003", "LIC-0003", 1, 0),
        ),
        0,
    ),
    (
        "software_license",
        "software_license_field_coverage_assurance",
        {},
        (
            "status records filled_product filled_vendor filled_seats "
            "filled_annual_cost filled_expires_on"
        ),
        (("active", 2, 2, 0, 2, 2, 2), ("expiring", 1, 1, 0, 1, 1, 1)),
        0,
    ),
    (
        "software_license",
        "software_license_ref_integrity_assurance",
        {},
        "status records refs_declared linked_vendor unlinked_vendor targets_vendor",
        (("active", 2, 1, 0, 2, 0), ("expiring", 1, 1, 0, 1, 0)),
        0,
    ),
    (
        "software_license",
        "software_license_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "expiring",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
    (
        "vendor",
        "vendor_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 1, 1, 0, "VEN-0003", "VEN-0003", 1, 0),
            ("prospect", 2, 2, 0, "VEN-0001", "VEN-0002", 0, 2),
        ),
        0,
    ),
    (
        "vendor",
        "vendor_field_coverage_assurance",
        {},
        "status records filled_name filled_category filled_contact_email filled_payment_terms_days",
        (("active", 1, 1, 1, 0, 1), ("prospect", 2, 2, 2, 0, 2)),
        0,
    ),
    (
        "vendor",
        "vendor_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("active", 1, 0), ("prospect", 2, 0)),
        0,
    ),
    (
        "vendor",
        "vendor_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "prospect",
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
    (
        "purchase_order",
        "purchase_order_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("approved", 1, 1, 0, "PUR-0003", "PUR-0003", 1, 0),
            ("draft", 2, 2, 0, "PUR-0001", "PUR-0002", 0, 2),
        ),
        0,
    ),
    (
        "purchase_order",
        "purchase_order_field_coverage_assurance",
        {},
        (
            "status records filled_vendor filled_description filled_amount "
            "filled_ordered_on filled_expected_on"
        ),
        (("approved", 1, 1, 1, 1, 1, 1), ("draft", 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "purchase_order",
        "purchase_order_ref_integrity_assurance",
        {},
        "status records refs_declared linked_vendor unlinked_vendor targets_vendor",
        (("approved", 1, 1, 1, 0, 1), ("draft", 2, 1, 2, 0, 2)),
        0,
    ),
    (
        "purchase_order",
        "purchase_order_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "approved",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
]


def seed_assurance_exact(store, seeder, entity):
    notes = ("alpha note", "beta", "")
    records = [seeder.seed(entity, notes=note) for note in notes]
    targets = list(ENTITIES[entity].transitions.get(records[0]["status"], ()))
    if targets:
        move_record(store, entity, records[2], targets[0])
        pass
    return records


@pytest.mark.parametrize("entity,name,params,columns,rows,alerts", CASES)
def test_assurance_exact_literal(
    store, seeder, monkeypatch, entity, name, params, columns, rows, alerts
):
    pin_clock(monkeypatch, PINNED)
    seed_assurance_exact(store, seeder, entity)
    result = report_result(store, name, **params)
    expect_rows(result, columns, *rows)
    assert result["alerts"] == alerts
