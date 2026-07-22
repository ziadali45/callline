"""Assurance variant3 literal scenario tables for the interactions group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "call",
        "call_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("queued", 5, 5, 0, "CAL-0001", "CAL-0005", 1, 4),
            ("ringing", 4, 4, 0, "CAL-0006", "CAL-0009", 2, 2),
        ),
    ),
    (
        "call",
        "call_field_coverage_assurance",
        (
            "status records filled_queue filled_agent filled_caller_number "
            "filled_started_at filled_wait_seconds filled_talk_seconds "
            "filled_wrapup_seconds filled_disposition"
        ),
        (("queued", 5, 5, 0, 5, 5, 5, 5, 5, 0), ("ringing", 4, 4, 0, 4, 4, 4, 4, 4, 0)),
    ),
    (
        "call",
        "call_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_agent unlinked_agent targets_agent "
            "linked_disposition unlinked_disposition targets_disposition"
        ),
        (("queued", 5, 3, 5, 0, 5, 0, 5, 0, 0, 5, 0), ("ringing", 4, 3, 4, 0, 4, 0, 4, 0, 0, 4, 0)),
    ),
    (
        "call",
        "call_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("queued", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("ringing", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "interaction",
        "interaction_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("open", 5, 5, 0, "INT-0001", "INT-0005", 1, 4),
            ("pending", 4, 4, 0, "INT-0006", "INT-0009", 2, 2),
        ),
    ),
    (
        "interaction",
        "interaction_field_coverage_assurance",
        (
            "status records filled_queue filled_agent filled_channel "
            "filled_customer_ref filled_started_at "
            "filled_first_response_seconds filled_resolved"
        ),
        (("open", 5, 5, 0, 5, 5, 5, 0, 5), ("pending", 4, 4, 0, 4, 4, 4, 0, 4)),
    ),
    (
        "interaction",
        "interaction_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_agent unlinked_agent targets_agent"
        ),
        (("open", 5, 2, 5, 0, 5, 0, 5, 0), ("pending", 4, 2, 4, 0, 4, 0, 4, 0)),
    ),
    (
        "interaction",
        "interaction_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("open", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("pending", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "callback",
        "callback_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("due", 4, 4, 0, "CBK-0006", "CBK-0009", 2, 2),
            ("scheduled", 5, 5, 0, "CBK-0001", "CBK-0005", 1, 4),
        ),
    ),
    (
        "callback",
        "callback_field_coverage_assurance",
        (
            "status records filled_queue filled_agent filled_phone_number "
            "filled_due_at filled_attempts filled_reason"
        ),
        (("due", 4, 4, 0, 4, 4, 4, 4), ("scheduled", 5, 5, 0, 5, 5, 5, 5)),
    ),
    (
        "callback",
        "callback_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_agent unlinked_agent targets_agent"
        ),
        (("due", 4, 2, 4, 0, 4, 0, 4, 0), ("scheduled", 5, 2, 5, 0, 5, 0, 5, 0)),
    ),
    (
        "callback",
        "callback_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("due", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "scheduled",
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
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
