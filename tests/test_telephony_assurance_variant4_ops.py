"""Assurance variant4 literal scenario tables for the telephony group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "trunk",
        "trunk_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 5, 5, 0, "TRK-0007", "TRK-0011", 3, 2),
            ("provisioning", 6, 6, 0, "TRK-0001", "TRK-0006", 1, 5),
        ),
    ),
    (
        "trunk",
        "trunk_field_coverage_assurance",
        (
            "status records filled_name filled_provider filled_channels "
            "filled_monthly_cost filled_site"
        ),
        (("active", 5, 5, 5, 5, 5, 0), ("provisioning", 6, 6, 6, 6, 6, 0)),
    ),
    (
        "trunk",
        "trunk_ref_integrity_assurance",
        "status records refs_declared linked_site unlinked_site targets_site",
        (("active", 5, 1, 0, 5, 0), ("provisioning", 6, 1, 0, 6, 0)),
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
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "provisioning",
                6,
                0,
                0,
                6,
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
            ("assigned", 5, 5, 0, "EXT-0007", "EXT-0011", 3, 2),
            ("available", 6, 6, 0, "EXT-0001", "EXT-0006", 1, 5),
        ),
    ),
    (
        "extension",
        "extension_field_coverage_assurance",
        "status records filled_number filled_agent filled_queue filled_site",
        (("assigned", 5, 5, 5, 0, 0), ("available", 6, 6, 6, 0, 0)),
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
            ("assigned", 5, 3, 5, 0, 5, 0, 5, 0, 0, 5, 0),
            ("available", 6, 3, 6, 0, 6, 0, 6, 0, 0, 6, 0),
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
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "available",
                6,
                0,
                0,
                6,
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
            ("draft", 6, 6, 0, "IVR-0001", "IVR-0006", 1, 5),
            ("testing", 5, 5, 0, "IVR-0007", "IVR-0011", 3, 2),
        ),
    ),
    (
        "ivr_flow",
        "ivr_flow_field_coverage_assurance",
        ("status records filled_name filled_queue filled_version filled_entry_number"),
        (("draft", 6, 6, 6, 6, 6), ("testing", 5, 5, 5, 5, 5)),
    ),
    (
        "ivr_flow",
        "ivr_flow_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("draft", 6, 1, 6, 0, 6), ("testing", 5, 1, 5, 0, 5)),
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
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("testing", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "ivr_node",
        "ivr_node_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 6, 6, 0, "IVN-0001", "IVN-0006", 1, 5),
            ("retired", 5, 5, 0, "IVN-0007", "IVN-0011", 3, 2),
        ),
    ),
    (
        "ivr_node",
        "ivr_node_field_coverage_assurance",
        "status records filled_flow filled_name filled_kind filled_digit",
        (("active", 6, 6, 6, 6, 0), ("retired", 5, 5, 5, 5, 0)),
    ),
    (
        "ivr_node",
        "ivr_node_ref_integrity_assurance",
        "status records refs_declared linked_flow unlinked_flow targets_flow",
        (("active", 6, 1, 6, 0, 6), ("retired", 5, 1, 5, 0, 5)),
    ),
    (
        "ivr_node",
        "ivr_node_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "recording",
        "recording_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("reviewed", 5, 5, 0, "REC-0007", "REC-0011", 3, 2),
            ("stored", 6, 6, 0, "REC-0001", "REC-0006", 1, 5),
        ),
    ),
    (
        "recording",
        "recording_field_coverage_assurance",
        (
            "status records filled_call filled_storage_ref "
            "filled_duration_seconds filled_recorded_at "
            "filled_retention_until filled_consent"
        ),
        (("reviewed", 5, 5, 5, 5, 5, 5, 5), ("stored", 6, 6, 6, 6, 6, 6, 6)),
    ),
    (
        "recording",
        "recording_ref_integrity_assurance",
        "status records refs_declared linked_call unlinked_call targets_call",
        (("reviewed", 5, 1, 5, 0, 5), ("stored", 6, 1, 6, 0, 6)),
    ),
    (
        "recording",
        "recording_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "reviewed",
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("stored", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "retention_policy",
        "retention_policy_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 5, 5, 0, "RTP-0007", "RTP-0011", 3, 2),
            ("draft", 6, 6, 0, "RTP-0001", "RTP-0006", 1, 5),
        ),
    ),
    (
        "retention_policy",
        "retention_policy_field_coverage_assurance",
        ("status records filled_name filled_category filled_retain_days filled_legal_basis"),
        (("active", 5, 5, 5, 5, 5), ("draft", 6, 6, 6, 6, 6)),
    ),
    (
        "retention_policy",
        "retention_policy_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 5, 0), ("draft", 6, 0)),
    ),
    (
        "retention_policy",
        "retention_policy_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant4_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 4, case)
