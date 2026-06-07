"""Assurance variant literal scenario tables for the telephony group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "trunk",
        "trunk_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 2, 2, 0, "TRK-0004", "TRK-0005", 1, 1),
            ("provisioning", 3, 3, 0, "TRK-0001", "TRK-0003", 0, 3),
        ),
    ),
    (
        "trunk",
        "trunk_field_coverage_assurance",
        (
            "status records filled_name filled_provider filled_channels "
            "filled_monthly_cost filled_site"
        ),
        (("active", 2, 2, 2, 2, 2, 0), ("provisioning", 3, 3, 3, 3, 3, 0)),
    ),
    (
        "trunk",
        "trunk_ref_integrity_assurance",
        "status records refs_declared linked_site unlinked_site targets_site",
        (("active", 2, 1, 0, 2, 0), ("provisioning", 3, 1, 0, 3, 0)),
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
            ("active", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "provisioning",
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
        "extension",
        "extension_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("assigned", 2, 2, 0, "EXT-0004", "EXT-0005", 1, 1),
            ("available", 3, 3, 0, "EXT-0001", "EXT-0003", 0, 3),
        ),
    ),
    (
        "extension",
        "extension_field_coverage_assurance",
        "status records filled_number filled_agent filled_queue filled_site",
        (("assigned", 2, 2, 2, 0, 0), ("available", 3, 3, 3, 0, 0)),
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
            ("assigned", 2, 3, 2, 0, 2, 0, 2, 0, 0, 2, 0),
            ("available", 3, 3, 3, 0, 3, 0, 3, 0, 0, 3, 0),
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
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "available",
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
        "ivr_flow",
        "ivr_flow_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 3, 3, 0, "IVR-0001", "IVR-0003", 0, 3),
            ("testing", 2, 2, 0, "IVR-0004", "IVR-0005", 1, 1),
        ),
    ),
    (
        "ivr_flow",
        "ivr_flow_field_coverage_assurance",
        ("status records filled_name filled_queue filled_version filled_entry_number"),
        (("draft", 3, 3, 3, 3, 3), ("testing", 2, 2, 2, 2, 2)),
    ),
    (
        "ivr_flow",
        "ivr_flow_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("draft", 3, 1, 3, 0, 3), ("testing", 2, 1, 2, 0, 2)),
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
            ("draft", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("testing", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "ivr_node",
        "ivr_node_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 3, 3, 0, "IVN-0001", "IVN-0003", 0, 3),
            ("retired", 2, 2, 0, "IVN-0004", "IVN-0005", 1, 1),
        ),
    ),
    (
        "ivr_node",
        "ivr_node_field_coverage_assurance",
        "status records filled_flow filled_name filled_kind filled_digit",
        (("active", 3, 3, 3, 3, 0), ("retired", 2, 2, 2, 2, 0)),
    ),
    (
        "ivr_node",
        "ivr_node_ref_integrity_assurance",
        "status records refs_declared linked_flow unlinked_flow targets_flow",
        (("active", 3, 1, 3, 0, 3), ("retired", 2, 1, 2, 0, 2)),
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
            ("active", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "recording",
        "recording_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("reviewed", 2, 2, 0, "REC-0004", "REC-0005", 1, 1),
            ("stored", 3, 3, 0, "REC-0001", "REC-0003", 0, 3),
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
        (("reviewed", 2, 2, 2, 2, 2, 2, 2), ("stored", 3, 3, 3, 3, 3, 3, 3)),
    ),
    (
        "recording",
        "recording_ref_integrity_assurance",
        "status records refs_declared linked_call unlinked_call targets_call",
        (("reviewed", 2, 1, 2, 0, 2), ("stored", 3, 1, 3, 0, 3)),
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
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("stored", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "retention_policy",
        "retention_policy_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 2, 2, 0, "RTP-0004", "RTP-0005", 1, 1),
            ("draft", 3, 3, 0, "RTP-0001", "RTP-0003", 0, 3),
        ),
    ),
    (
        "retention_policy",
        "retention_policy_field_coverage_assurance",
        ("status records filled_name filled_category filled_retain_days filled_legal_basis"),
        (("active", 2, 2, 2, 2, 2), ("draft", 3, 3, 3, 3, 3)),
    ),
    (
        "retention_policy",
        "retention_policy_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 2, 0), ("draft", 3, 0)),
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
            ("active", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, True, case)
