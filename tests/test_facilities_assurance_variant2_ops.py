"""Assurance variant2 literal scenario tables for the facilities group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "site",
        "site_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 3, 3, 0, "SIT-0005", "SIT-0007", 1, 2),
            ("planned", 4, 4, 0, "SIT-0001", "SIT-0004", 1, 3),
        ),
    ),
    (
        "site",
        "site_field_coverage_assurance",
        (
            "status records filled_name filled_city filled_country "
            "filled_capacity_seats filled_opened_on"
        ),
        (("active", 3, 3, 3, 3, 3, 3), ("planned", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "site",
        "site_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 3, 0), ("planned", 4, 0)),
    ),
    (
        "site",
        "site_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("planned", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "workstation",
        "workstation_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("assigned", 3, 3, 0, "WKS-0005", "WKS-0007", 1, 2),
            ("available", 4, 4, 0, "WKS-0001", "WKS-0004", 1, 3),
        ),
    ),
    (
        "workstation",
        "workstation_field_coverage_assurance",
        "status records filled_site filled_label filled_agent filled_floor",
        (("assigned", 3, 3, 3, 0, 0), ("available", 4, 4, 4, 0, 0)),
    ),
    (
        "workstation",
        "workstation_ref_integrity_assurance",
        (
            "status records refs_declared linked_site unlinked_site "
            "targets_site linked_agent unlinked_agent targets_agent"
        ),
        (("assigned", 3, 2, 3, 0, 3, 0, 3, 0), ("available", 4, 2, 4, 0, 4, 0, 4, 0)),
    ),
    (
        "workstation",
        "workstation_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "assigned",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "available",
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
    (
        "headset_asset",
        "headset_asset_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("in_stock", 4, 4, 0, "HED-0001", "HED-0004", 1, 3),
            ("issued", 3, 3, 0, "HED-0005", "HED-0007", 1, 2),
        ),
    ),
    (
        "headset_asset",
        "headset_asset_field_coverage_assurance",
        ("status records filled_serial filled_model filled_agent filled_purchased_on filled_cost"),
        (("in_stock", 4, 4, 4, 0, 4, 4), ("issued", 3, 3, 3, 0, 3, 3)),
    ),
    (
        "headset_asset",
        "headset_asset_ref_integrity_assurance",
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("in_stock", 4, 1, 0, 4, 0), ("issued", 3, 1, 0, 3, 0)),
    ),
    (
        "headset_asset",
        "headset_asset_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "in_stock",
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("issued", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "software_license",
        "software_license_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 4, 4, 0, "LIC-0001", "LIC-0004", 1, 3),
            ("expiring", 3, 3, 0, "LIC-0005", "LIC-0007", 1, 2),
        ),
    ),
    (
        "software_license",
        "software_license_field_coverage_assurance",
        (
            "status records filled_product filled_vendor filled_seats "
            "filled_annual_cost filled_expires_on"
        ),
        (("active", 4, 4, 0, 4, 4, 4), ("expiring", 3, 3, 0, 3, 3, 3)),
    ),
    (
        "software_license",
        "software_license_ref_integrity_assurance",
        ("status records refs_declared linked_vendor unlinked_vendor targets_vendor"),
        (("active", 4, 1, 0, 4, 0), ("expiring", 3, 1, 0, 3, 0)),
    ),
    (
        "software_license",
        "software_license_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "expiring",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
    (
        "vendor",
        "vendor_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 3, 3, 0, "VEN-0005", "VEN-0007", 1, 2),
            ("prospect", 4, 4, 0, "VEN-0001", "VEN-0004", 1, 3),
        ),
    ),
    (
        "vendor",
        "vendor_field_coverage_assurance",
        (
            "status records filled_name filled_category "
            "filled_contact_email filled_payment_terms_days"
        ),
        (("active", 3, 3, 3, 0, 3), ("prospect", 4, 4, 4, 0, 4)),
    ),
    (
        "vendor",
        "vendor_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 3, 0), ("prospect", 4, 0)),
    ),
    (
        "vendor",
        "vendor_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "prospect",
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
    (
        "purchase_order",
        "purchase_order_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 3, 3, 0, "PUR-0005", "PUR-0007", 1, 2),
            ("draft", 4, 4, 0, "PUR-0001", "PUR-0004", 1, 3),
        ),
    ),
    (
        "purchase_order",
        "purchase_order_field_coverage_assurance",
        (
            "status records filled_vendor filled_description filled_amount "
            "filled_ordered_on filled_expected_on"
        ),
        (("approved", 3, 3, 3, 3, 3, 3), ("draft", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "purchase_order",
        "purchase_order_ref_integrity_assurance",
        ("status records refs_declared linked_vendor unlinked_vendor targets_vendor"),
        (("approved", 3, 1, 3, 0, 3), ("draft", 4, 1, 4, 0, 4)),
    ),
    (
        "purchase_order",
        "purchase_order_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "approved",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant2_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 2, case)
