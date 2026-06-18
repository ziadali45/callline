"""Assurance variant2 literal scenario tables for the interactions group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "call",
        "call_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("queued", 4, 4, 0, "CAL-0001", "CAL-0004", 1, 3),
            ("ringing", 3, 3, 0, "CAL-0005", "CAL-0007", 1, 2),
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
        (("queued", 4, 4, 0, 4, 4, 4, 4, 4, 0), ("ringing", 3, 3, 0, 3, 3, 3, 3, 3, 0)),
    ),
    (
        "call",
        "call_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_agent unlinked_agent targets_agent "
            "linked_disposition unlinked_disposition targets_disposition"
        ),
        (("queued", 4, 3, 4, 0, 4, 0, 4, 0, 0, 4, 0), ("ringing", 3, 3, 3, 0, 3, 0, 3, 0, 0, 3, 0)),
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
            ("queued", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("ringing", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "interaction",
        "interaction_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("open", 4, 4, 0, "INT-0001", "INT-0004", 1, 3),
            ("pending", 3, 3, 0, "INT-0005", "INT-0007", 1, 2),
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
        (("open", 4, 4, 0, 4, 4, 4, 0, 4), ("pending", 3, 3, 0, 3, 3, 3, 0, 3)),
    ),
    (
        "interaction",
        "interaction_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_agent unlinked_agent targets_agent"
        ),
        (("open", 4, 2, 4, 0, 4, 0, 4, 0), ("pending", 3, 2, 3, 0, 3, 0, 3, 0)),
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
            ("open", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("pending", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "callback",
        "callback_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("due", 3, 3, 0, "CBK-0005", "CBK-0007", 1, 2),
            ("scheduled", 4, 4, 0, "CBK-0001", "CBK-0004", 1, 3),
        ),
    ),
    (
        "callback",
        "callback_field_coverage_assurance",
        (
            "status records filled_queue filled_agent filled_phone_number "
            "filled_due_at filled_attempts filled_reason"
        ),
        (("due", 3, 3, 0, 3, 3, 3, 3), ("scheduled", 4, 4, 0, 4, 4, 4, 4)),
    ),
    (
        "callback",
        "callback_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_agent unlinked_agent targets_agent"
        ),
        (("due", 3, 2, 3, 0, 3, 0, 3, 0), ("scheduled", 4, 2, 4, 0, 4, 0, 4, 0)),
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
            ("due", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "scheduled",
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
        "ticket",
        "ticket_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("assigned", 3, 3, 0, "TCK-0005", "TCK-0007", 1, 2),
            ("open", 4, 4, 0, "TCK-0001", "TCK-0004", 1, 3),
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
        (("assigned", 3, 3, 0, 3, 3, 3, 3, 3), ("open", 4, 4, 0, 4, 4, 4, 4, 4)),
    ),
    (
        "ticket",
        "ticket_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_agent unlinked_agent targets_agent"
        ),
        (("assigned", 3, 2, 3, 0, 3, 0, 3, 0), ("open", 4, 2, 4, 0, 4, 0, 4, 0)),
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
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("open", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "escalation",
        "escalation_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("acknowledged", 3, 3, 0, "ESC-0005", "ESC-0007", 1, 2),
            ("raised", 4, 4, 0, "ESC-0001", "ESC-0004", 1, 3),
        ),
    ),
    (
        "escalation",
        "escalation_field_coverage_assurance",
        (
            "status records filled_ticket filled_raised_by filled_level "
            "filled_reason filled_raised_at"
        ),
        (("acknowledged", 3, 3, 3, 3, 3, 3), ("raised", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "escalation",
        "escalation_ref_integrity_assurance",
        (
            "status records refs_declared linked_ticket unlinked_ticket "
            "targets_ticket linked_raised_by unlinked_raised_by "
            "targets_raised_by"
        ),
        (("acknowledged", 3, 2, 3, 0, 3, 3, 0, 3), ("raised", 4, 2, 4, 0, 4, 4, 0, 4)),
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
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("raised", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "survey_response",
        "survey_response_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("received", 4, 4, 0, "SUR-0001", "SUR-0004", 1, 3),
            ("reviewed", 3, 3, 0, "SUR-0005", "SUR-0007", 1, 2),
        ),
    ),
    (
        "survey_response",
        "survey_response_field_coverage_assurance",
        ("status records filled_call filled_agent filled_score filled_comment filled_received_at"),
        (("received", 4, 0, 4, 4, 0, 4), ("reviewed", 3, 0, 3, 3, 0, 3)),
    ),
    (
        "survey_response",
        "survey_response_ref_integrity_assurance",
        (
            "status records refs_declared linked_call unlinked_call "
            "targets_call linked_agent unlinked_agent targets_agent"
        ),
        (("received", 4, 2, 0, 4, 0, 4, 0, 4), ("reviewed", 3, 2, 0, 3, 0, 3, 0, 3)),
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
                "reviewed",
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
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant2_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 2, case)
