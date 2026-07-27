"""Assurance variant3 literal scenario tables for the facilities group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "site",
        "site_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 4, 4, 0, "SIT-0006", "SIT-0009", 2, 2),
            ("planned", 5, 5, 0, "SIT-0001", "SIT-0005", 1, 4),
        ),
    ),
    (
        "site",
        "site_field_coverage_assurance",
        (
            "status records filled_name filled_city filled_country "
            "filled_capacity_seats filled_opened_on"
        ),
        (("active", 4, 4, 4, 4, 4, 4), ("planned", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "site",
        "site_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 4, 0), ("planned", 5, 0)),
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
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("planned", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "workstation",
        "workstation_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("assigned", 4, 4, 0, "WKS-0006", "WKS-0009", 2, 2),
            ("available", 5, 5, 0, "WKS-0001", "WKS-0005", 1, 4),
        ),
    ),
    (
        "workstation",
        "workstation_field_coverage_assurance",
        "status records filled_site filled_label filled_agent filled_floor",
        (("assigned", 4, 4, 4, 0, 0), ("available", 5, 5, 5, 0, 0)),
    ),
    (
        "workstation",
        "workstation_ref_integrity_assurance",
        (
            "status records refs_declared linked_site unlinked_site "
            "targets_site linked_agent unlinked_agent targets_agent"
        ),
        (("assigned", 4, 2, 4, 0, 4, 0, 4, 0), ("available", 5, 2, 5, 0, 5, 0, 5, 0)),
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
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "available",
                5,
                0,
                0,
                5,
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
            ("in_stock", 5, 5, 0, "HED-0001", "HED-0005", 1, 4),
            ("issued", 4, 4, 0, "HED-0006", "HED-0009", 2, 2),
        ),
    ),
    (
        "headset_asset",
        "headset_asset_field_coverage_assurance",
        ("status records filled_serial filled_model filled_agent filled_purchased_on filled_cost"),
        (("in_stock", 5, 5, 5, 0, 5, 5), ("issued", 4, 4, 4, 0, 4, 4)),
    ),
    (
        "headset_asset",
        "headset_asset_ref_integrity_assurance",
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("in_stock", 5, 1, 0, 5, 0), ("issued", 4, 1, 0, 4, 0)),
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
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("issued", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
