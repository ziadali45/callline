"""Assurance variant3 literal scenario tables for the telephony group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "trunk",
        "trunk_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 4, 4, 0, "TRK-0006", "TRK-0009", 2, 2),
            ("provisioning", 5, 5, 0, "TRK-0001", "TRK-0005", 1, 4),
        ),
    ),
    (
        "trunk",
        "trunk_field_coverage_assurance",
        (
            "status records filled_name filled_provider filled_channels "
            "filled_monthly_cost filled_site"
        ),
        (("active", 4, 4, 4, 4, 4, 0), ("provisioning", 5, 5, 5, 5, 5, 0)),
    ),
    (
        "trunk",
        "trunk_ref_integrity_assurance",
        "status records refs_declared linked_site unlinked_site targets_site",
        (("active", 4, 1, 0, 4, 0), ("provisioning", 5, 1, 0, 5, 0)),
    ),
    (
        "trunk",
        "trunk_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "provisioning",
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
        "extension",
        "extension_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("assigned", 4, 4, 0, "EXT-0006", "EXT-0009", 2, 2),
            ("available", 5, 5, 0, "EXT-0001", "EXT-0005", 1, 4),
        ),
    ),
    (
        "extension",
        "extension_field_coverage_assurance",
        "status records filled_number filled_agent filled_queue filled_site",
        (("assigned", 4, 4, 4, 0, 0), ("available", 5, 5, 5, 0, 0)),
    ),
    (
        "extension",
        "extension_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_queue unlinked_queue targets_queue "
            "linked_site unlinked_site targets_site"
        ),
        (
            ("assigned", 4, 3, 4, 0, 4, 0, 4, 0, 0, 4, 0),
            ("available", 5, 3, 5, 0, 5, 0, 5, 0, 0, 5, 0),
        ),
    ),
    (
        "extension",
        "extension_timestamp_integrity_assurance",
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
        "ivr_flow",
        "ivr_flow_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 5, 5, 0, "IVR-0001", "IVR-0005", 1, 4),
            ("testing", 4, 4, 0, "IVR-0006", "IVR-0009", 2, 2),
        ),
    ),
    (
        "ivr_flow",
        "ivr_flow_field_coverage_assurance",
        ("status records filled_name filled_queue filled_version filled_entry_number"),
        (("draft", 5, 5, 5, 5, 5), ("testing", 4, 4, 4, 4, 4)),
    ),
    (
        "ivr_flow",
        "ivr_flow_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("draft", 5, 1, 5, 0, 5), ("testing", 4, 1, 4, 0, 4)),
    ),
    (
        "ivr_flow",
        "ivr_flow_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("testing", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
