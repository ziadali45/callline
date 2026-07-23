"""Assurance variant3 literal scenario tables for the campaigns group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "campaign",
        "campaign_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 4, 4, 0, "CMP-0006", "CMP-0009", 2, 2),
            ("draft", 5, 5, 0, "CMP-0001", "CMP-0005", 1, 4),
        ),
    ),
    (
        "campaign",
        "campaign_field_coverage_assurance",
        (
            "status records filled_client filled_name filled_starts_on "
            "filled_ends_on filled_budget filled_target_conversions"
        ),
        (("active", 4, 4, 4, 4, 4, 4, 4), ("draft", 5, 5, 5, 5, 5, 5, 5)),
    ),
    (
        "campaign",
        "campaign_ref_integrity_assurance",
        ("status records refs_declared linked_client unlinked_client targets_client"),
        (("active", 4, 1, 4, 0, 4), ("draft", 5, 1, 5, 0, 5)),
    ),
    (
        "campaign",
        "campaign_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "campaign_list",
        "campaign_list_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("loading", 5, 5, 0, "CML-0001", "CML-0005", 1, 4),
            ("ready", 4, 4, 0, "CML-0006", "CML-0009", 2, 2),
        ),
    ),
    (
        "campaign_list",
        "campaign_list_field_coverage_assurance",
        (
            "status records filled_campaign filled_name filled_source "
            "filled_record_count filled_loaded_on"
        ),
        (("loading", 5, 5, 5, 5, 5, 5), ("ready", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "campaign_list",
        "campaign_list_ref_integrity_assurance",
        ("status records refs_declared linked_campaign unlinked_campaign targets_campaign"),
        (("loading", 5, 1, 5, 0, 5), ("ready", 4, 1, 4, 0, 4)),
    ),
    (
        "campaign_list",
        "campaign_list_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("loading", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("ready", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "lead",
        "lead_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("new", 5, 5, 0, "LED-0001", "LED-0005", 1, 4),
            ("queued", 4, 4, 0, "LED-0006", "LED-0009", 2, 2),
        ),
    ),
    (
        "lead",
        "lead_field_coverage_assurance",
        (
            "status records filled_list filled_name filled_phone_number "
            "filled_priority filled_attempts filled_last_attempt_at"
        ),
        (("new", 5, 5, 5, 5, 5, 5, 0), ("queued", 4, 4, 4, 4, 4, 4, 0)),
    ),
    (
        "lead",
        "lead_ref_integrity_assurance",
        "status records refs_declared linked_list unlinked_list targets_list",
        (("new", 5, 1, 5, 0, 5), ("queued", 4, 1, 4, 0, 4)),
    ),
    (
        "lead",
        "lead_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("new", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("queued", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
