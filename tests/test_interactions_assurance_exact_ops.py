"""Assurance exact literal scenario tables for the interactions group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "call",
        "call_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("queued", 2, 2, 0, "CAL-0001", "CAL-0002", 0, 2),
            ("ringing", 1, 1, 0, "CAL-0003", "CAL-0003", 1, 0),
        ),
        0,
    ),
    (
        "call",
        "call_field_coverage_assurance",
        {},
        (
            "status records filled_queue filled_agent filled_caller_number "
            "filled_started_at filled_wait_seconds filled_talk_seconds "
            "filled_wrapup_seconds filled_disposition"
        ),
        (("queued", 2, 2, 0, 2, 2, 2, 2, 2, 0), ("ringing", 1, 1, 0, 1, 1, 1, 1, 1, 0)),
        0,
    ),
    (
        "call",
        "call_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_queue unlinked_queue targets_queue "
            "linked_agent unlinked_agent targets_agent linked_disposition "
            "unlinked_disposition targets_disposition"
        ),
        (("queued", 2, 3, 2, 0, 2, 0, 2, 0, 0, 2, 0), ("ringing", 1, 3, 1, 0, 1, 0, 1, 0, 0, 1, 0)),
        0,
    ),
    (
        "call",
        "call_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("queued", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("ringing", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "interaction",
        "interaction_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("open", 2, 2, 0, "INT-0001", "INT-0002", 0, 2),
            ("pending", 1, 1, 0, "INT-0003", "INT-0003", 1, 0),
        ),
        0,
    ),
    (
        "interaction",
        "interaction_field_coverage_assurance",
        {},
        (
            "status records filled_queue filled_agent filled_channel "
            "filled_customer_ref filled_started_at filled_first_response_seconds "
            "filled_resolved"
        ),
        (("open", 2, 2, 0, 2, 2, 2, 0, 2), ("pending", 1, 1, 0, 1, 1, 1, 0, 1)),
        0,
    ),
    (
        "interaction",
        "interaction_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_queue unlinked_queue targets_queue "
            "linked_agent unlinked_agent targets_agent"
        ),
        (("open", 2, 2, 2, 0, 2, 0, 2, 0), ("pending", 1, 2, 1, 0, 1, 0, 1, 0)),
        0,
    ),
    (
        "interaction",
        "interaction_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("open", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("pending", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "callback",
        "callback_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("due", 1, 1, 0, "CBK-0003", "CBK-0003", 1, 0),
            ("scheduled", 2, 2, 0, "CBK-0001", "CBK-0002", 0, 2),
        ),
        0,
    ),
    (
        "callback",
        "callback_field_coverage_assurance",
        {},
        (
            "status records filled_queue filled_agent filled_phone_number "
            "filled_due_at filled_attempts filled_reason"
        ),
        (("due", 1, 1, 0, 1, 1, 1, 1), ("scheduled", 2, 2, 0, 2, 2, 2, 2)),
        0,
    ),
    (
        "callback",
        "callback_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_queue unlinked_queue targets_queue "
            "linked_agent unlinked_agent targets_agent"
        ),
        (("due", 1, 2, 1, 0, 1, 0, 1, 0), ("scheduled", 2, 2, 2, 0, 2, 0, 2, 0)),
        0,
    ),
    (
        "callback",
        "callback_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("due", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "scheduled",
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
        0,
    ),
    (
        "ticket",
        "ticket_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("assigned", 1, 1, 0, "TCK-0003", "TCK-0003", 1, 0),
            ("open", 2, 2, 0, "TCK-0001", "TCK-0002", 0, 2),
        ),
        0,
    ),
    (
        "ticket",
        "ticket_field_coverage_assurance",
        {},
        (
            "status records filled_queue filled_agent filled_subject "
            "filled_priority filled_opened_at filled_due_at filled_customer_ref"
        ),
        (("assigned", 1, 1, 0, 1, 1, 1, 1, 1), ("open", 2, 2, 0, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "ticket",
        "ticket_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_queue unlinked_queue targets_queue "
            "linked_agent unlinked_agent targets_agent"
        ),
        (("assigned", 1, 2, 1, 0, 1, 0, 1, 0), ("open", 2, 2, 2, 0, 2, 0, 2, 0)),
        0,
    ),
    (
        "ticket",
        "ticket_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "assigned",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("open", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "escalation",
        "escalation_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("acknowledged", 1, 1, 0, "ESC-0003", "ESC-0003", 1, 0),
            ("raised", 2, 2, 0, "ESC-0001", "ESC-0002", 0, 2),
        ),
        0,
    ),
    (
        "escalation",
        "escalation_field_coverage_assurance",
        {},
        "status records filled_ticket filled_raised_by filled_level filled_reason filled_raised_at",
        (("acknowledged", 1, 1, 1, 1, 1, 1), ("raised", 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "escalation",
        "escalation_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_ticket unlinked_ticket "
            "targets_ticket linked_raised_by unlinked_raised_by targets_raised_by"
        ),
        (("acknowledged", 1, 2, 1, 0, 1, 1, 0, 1), ("raised", 2, 2, 2, 0, 2, 2, 0, 2)),
        0,
    ),
    (
        "escalation",
        "escalation_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "acknowledged",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("raised", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "survey_response",
        "survey_response_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("received", 2, 2, 0, "SUR-0001", "SUR-0002", 0, 2),
            ("reviewed", 1, 1, 0, "SUR-0003", "SUR-0003", 1, 0),
        ),
        0,
    ),
    (
        "survey_response",
        "survey_response_field_coverage_assurance",
        {},
        "status records filled_call filled_agent filled_score filled_comment filled_received_at",
        (("received", 2, 0, 2, 2, 0, 2), ("reviewed", 1, 0, 1, 1, 0, 1)),
        0,
    ),
    (
        "survey_response",
        "survey_response_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_call unlinked_call targets_call "
            "linked_agent unlinked_agent targets_agent"
        ),
        (("received", 2, 2, 0, 2, 0, 2, 0, 2), ("reviewed", 1, 2, 0, 1, 0, 1, 0, 1)),
        0,
    ),
    (
        "survey_response",
        "survey_response_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "received",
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
                "reviewed",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
]


def seed_assurance_exact(store, seeder, entity):
    notes = ("alpha note", "beta", "")
    records = [seeder.seed(entity, notes=note) for note in notes]
    targets = list(ENTITIES[entity].transitions.get(records[0]["status"], ()))
    if targets:
        move_record(store, entity, records[2], targets[0])
        pass
    return records


@pytest.mark.parametrize("entity,name,params,columns,rows,alerts", CASES)
def test_assurance_exact_literal(
    store, seeder, monkeypatch, entity, name, params, columns, rows, alerts
):
    pin_clock(monkeypatch, PINNED)
    seed_assurance_exact(store, seeder, entity)
    result = report_result(store, name, **params)
    expect_rows(result, columns, *rows)
    assert result["alerts"] == alerts
