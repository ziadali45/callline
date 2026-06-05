"""Assurance variant literal scenario tables for the interactions group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "call",
        "call_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("queued", 3, 3, 0, "CAL-0001", "CAL-0003", 0, 3),
            ("ringing", 2, 2, 0, "CAL-0004", "CAL-0005", 1, 1),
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
        (("queued", 3, 3, 0, 3, 3, 3, 3, 3, 0), ("ringing", 2, 2, 0, 2, 2, 2, 2, 2, 0)),
    ),
    (
        "call",
        "call_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_agent unlinked_agent targets_agent "
            "linked_disposition unlinked_disposition targets_disposition"
        ),
        (("queued", 3, 3, 3, 0, 3, 0, 3, 0, 0, 3, 0), ("ringing", 2, 3, 2, 0, 2, 0, 2, 0, 0, 2, 0)),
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
            ("queued", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("ringing", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "interaction",
        "interaction_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("open", 3, 3, 0, "INT-0001", "INT-0003", 0, 3),
            ("pending", 2, 2, 0, "INT-0004", "INT-0005", 1, 1),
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
        (("open", 3, 3, 0, 3, 3, 3, 0, 3), ("pending", 2, 2, 0, 2, 2, 2, 0, 2)),
    ),
    (
        "interaction",
        "interaction_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_agent unlinked_agent targets_agent"
        ),
        (("open", 3, 2, 3, 0, 3, 0, 3, 0), ("pending", 2, 2, 2, 0, 2, 0, 2, 0)),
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
            ("open", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("pending", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "callback",
        "callback_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("due", 2, 2, 0, "CBK-0004", "CBK-0005", 1, 1),
            ("scheduled", 3, 3, 0, "CBK-0001", "CBK-0003", 0, 3),
        ),
    ),
    (
        "callback",
        "callback_field_coverage_assurance",
        (
            "status records filled_queue filled_agent filled_phone_number "
            "filled_due_at filled_attempts filled_reason"
        ),
        (("due", 2, 2, 0, 2, 2, 2, 2), ("scheduled", 3, 3, 0, 3, 3, 3, 3)),
    ),
    (
        "callback",
        "callback_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_agent unlinked_agent targets_agent"
        ),
        (("due", 2, 2, 2, 0, 2, 0, 2, 0), ("scheduled", 3, 2, 3, 0, 3, 0, 3, 0)),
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
            ("due", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "scheduled",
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
        "ticket",
        "ticket_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("assigned", 2, 2, 0, "TCK-0004", "TCK-0005", 1, 1),
            ("open", 3, 3, 0, "TCK-0001", "TCK-0003", 0, 3),
        ),
    ),
    (
        "ticket",
        "ticket_field_coverage_assurance",
        (
            "status records filled_queue filled_agent filled_subject "
            "filled_priority filled_opened_at filled_due_at "
            "filled_customer_ref"
        ),
        (("assigned", 2, 2, 0, 2, 2, 2, 2, 2), ("open", 3, 3, 0, 3, 3, 3, 3, 3)),
    ),
    (
        "ticket",
        "ticket_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_agent unlinked_agent targets_agent"
        ),
        (("assigned", 2, 2, 2, 0, 2, 0, 2, 0), ("open", 3, 2, 3, 0, 3, 0, 3, 0)),
    ),
    (
        "ticket",
        "ticket_timestamp_integrity_assurance",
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
            ("open", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "escalation",
        "escalation_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("acknowledged", 2, 2, 0, "ESC-0004", "ESC-0005", 1, 1),
            ("raised", 3, 3, 0, "ESC-0001", "ESC-0003", 0, 3),
        ),
    ),
    (
        "escalation",
        "escalation_field_coverage_assurance",
        (
            "status records filled_ticket filled_raised_by filled_level "
            "filled_reason filled_raised_at"
        ),
        (("acknowledged", 2, 2, 2, 2, 2, 2), ("raised", 3, 3, 3, 3, 3, 3)),
    ),
    (
        "escalation",
        "escalation_ref_integrity_assurance",
        (
            "status records refs_declared linked_ticket unlinked_ticket "
            "targets_ticket linked_raised_by unlinked_raised_by "
            "targets_raised_by"
        ),
        (("acknowledged", 2, 2, 2, 0, 2, 2, 0, 2), ("raised", 3, 2, 3, 0, 3, 3, 0, 3)),
    ),
    (
        "escalation",
        "escalation_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "acknowledged",
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("raised", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "survey_response",
        "survey_response_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("received", 3, 3, 0, "SUR-0001", "SUR-0003", 0, 3),
            ("reviewed", 2, 2, 0, "SUR-0004", "SUR-0005", 1, 1),
        ),
    ),
    (
        "survey_response",
        "survey_response_field_coverage_assurance",
        ("status records filled_call filled_agent filled_score filled_comment filled_received_at"),
        (("received", 3, 0, 3, 3, 0, 3), ("reviewed", 2, 0, 2, 2, 0, 2)),
    ),
    (
        "survey_response",
        "survey_response_ref_integrity_assurance",
        (
            "status records refs_declared linked_call unlinked_call "
            "targets_call linked_agent unlinked_agent targets_agent"
        ),
        (("received", 3, 2, 0, 3, 0, 3, 0, 3), ("reviewed", 2, 2, 0, 2, 0, 2, 0, 2)),
    ),
    (
        "survey_response",
        "survey_response_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "received",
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
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, True, case)
