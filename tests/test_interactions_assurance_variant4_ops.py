"""Assurance variant4 literal scenario tables for the interactions group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "call",
        "call_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("queued", 6, 6, 0, "CAL-0001", "CAL-0006", 1, 5),
            ("ringing", 5, 5, 0, "CAL-0007", "CAL-0011", 3, 2),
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
        (("queued", 6, 6, 0, 6, 6, 6, 6, 6, 0), ("ringing", 5, 5, 0, 5, 5, 5, 5, 5, 0)),
    ),
    (
        "call",
        "call_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_agent unlinked_agent targets_agent "
            "linked_disposition unlinked_disposition targets_disposition"
        ),
        (("queued", 6, 3, 6, 0, 6, 0, 6, 0, 0, 6, 0), ("ringing", 5, 3, 5, 0, 5, 0, 5, 0, 0, 5, 0)),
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
            ("queued", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("ringing", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "interaction",
        "interaction_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("open", 6, 6, 0, "INT-0001", "INT-0006", 1, 5),
            ("pending", 5, 5, 0, "INT-0007", "INT-0011", 3, 2),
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
        (("open", 6, 6, 0, 6, 6, 6, 0, 6), ("pending", 5, 5, 0, 5, 5, 5, 0, 5)),
    ),
    (
        "interaction",
        "interaction_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_agent unlinked_agent targets_agent"
        ),
        (("open", 6, 2, 6, 0, 6, 0, 6, 0), ("pending", 5, 2, 5, 0, 5, 0, 5, 0)),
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
            ("open", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("pending", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "callback",
        "callback_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("due", 5, 5, 0, "CBK-0007", "CBK-0011", 3, 2),
            ("scheduled", 6, 6, 0, "CBK-0001", "CBK-0006", 1, 5),
        ),
    ),
    (
        "callback",
        "callback_field_coverage_assurance",
        (
            "status records filled_queue filled_agent filled_phone_number "
            "filled_due_at filled_attempts filled_reason"
        ),
        (("due", 5, 5, 0, 5, 5, 5, 5), ("scheduled", 6, 6, 0, 6, 6, 6, 6)),
    ),
    (
        "callback",
        "callback_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_agent unlinked_agent targets_agent"
        ),
        (("due", 5, 2, 5, 0, 5, 0, 5, 0), ("scheduled", 6, 2, 6, 0, 6, 0, 6, 0)),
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
            ("due", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "scheduled",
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
        "ticket",
        "ticket_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("assigned", 5, 5, 0, "TCK-0007", "TCK-0011", 3, 2),
            ("open", 6, 6, 0, "TCK-0001", "TCK-0006", 1, 5),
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
        (("assigned", 5, 5, 0, 5, 5, 5, 5, 5), ("open", 6, 6, 0, 6, 6, 6, 6, 6)),
    ),
    (
        "ticket",
        "ticket_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_agent unlinked_agent targets_agent"
        ),
        (("assigned", 5, 2, 5, 0, 5, 0, 5, 0), ("open", 6, 2, 6, 0, 6, 0, 6, 0)),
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
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("open", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "escalation",
        "escalation_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("acknowledged", 5, 5, 0, "ESC-0007", "ESC-0011", 3, 2),
            ("raised", 6, 6, 0, "ESC-0001", "ESC-0006", 1, 5),
        ),
    ),
    (
        "escalation",
        "escalation_field_coverage_assurance",
        (
            "status records filled_ticket filled_raised_by filled_level "
            "filled_reason filled_raised_at"
        ),
        (("acknowledged", 5, 5, 5, 5, 5, 5), ("raised", 6, 6, 6, 6, 6, 6)),
    ),
    (
        "escalation",
        "escalation_ref_integrity_assurance",
        (
            "status records refs_declared linked_ticket unlinked_ticket "
            "targets_ticket linked_raised_by unlinked_raised_by "
            "targets_raised_by"
        ),
        (("acknowledged", 5, 2, 5, 0, 5, 5, 0, 5), ("raised", 6, 2, 6, 0, 6, 6, 0, 6)),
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
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("raised", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "survey_response",
        "survey_response_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("received", 6, 6, 0, "SUR-0001", "SUR-0006", 1, 5),
            ("reviewed", 5, 5, 0, "SUR-0007", "SUR-0011", 3, 2),
        ),
    ),
    (
        "survey_response",
        "survey_response_field_coverage_assurance",
        ("status records filled_call filled_agent filled_score filled_comment filled_received_at"),
        (("received", 6, 0, 6, 6, 0, 6), ("reviewed", 5, 0, 5, 5, 0, 5)),
    ),
    (
        "survey_response",
        "survey_response_ref_integrity_assurance",
        (
            "status records refs_declared linked_call unlinked_call "
            "targets_call linked_agent unlinked_agent targets_agent"
        ),
        (("received", 6, 2, 0, 6, 0, 6, 0, 6), ("reviewed", 5, 2, 0, 5, 0, 5, 0, 5)),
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
                6,
                0,
                0,
                6,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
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
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant4_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 4, case)
