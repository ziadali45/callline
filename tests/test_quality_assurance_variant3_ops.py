"""Assurance variant3 literal scenario tables for the quality group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "qa_criterion",
        "qa_criterion_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 4, 4, 0, "QAC-0006", "QAC-0009", 2, 2),
            ("draft", 5, 5, 0, "QAC-0001", "QAC-0005", 1, 4),
        ),
    ),
    (
        "qa_criterion",
        "qa_criterion_field_coverage_assurance",
        (
            "status records filled_name filled_category filled_weight "
            "filled_critical filled_description"
        ),
        (("active", 4, 4, 4, 4, 4, 0), ("draft", 5, 5, 5, 5, 5, 0)),
    ),
    (
        "qa_criterion",
        "qa_criterion_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 4, 0), ("draft", 5, 0)),
    ),
    (
        "qa_criterion",
        "qa_criterion_timestamp_integrity_assurance",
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
        "qa_evaluation",
        "qa_evaluation_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 5, 5, 0, "QAE-0001", "QAE-0005", 1, 4),
            ("submitted", 4, 4, 0, "QAE-0006", "QAE-0009", 2, 2),
        ),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_field_coverage_assurance",
        (
            "status records filled_agent filled_evaluator filled_call "
            "filled_score filled_evaluated_at filled_notes_summary"
        ),
        (("draft", 5, 5, 5, 0, 5, 5, 0), ("submitted", 4, 4, 4, 0, 4, 4, 0)),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_evaluator unlinked_evaluator "
            "targets_evaluator linked_call unlinked_call targets_call"
        ),
        (
            ("draft", 5, 3, 5, 0, 5, 5, 0, 5, 0, 5, 0),
            ("submitted", 4, 3, 4, 0, 4, 4, 0, 4, 0, 4, 0),
        ),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "submitted",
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
        "coaching_session",
        "coaching_session_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("completed", 4, 4, 0, "COA-0006", "COA-0009", 2, 2),
            ("scheduled", 5, 5, 0, "COA-0001", "COA-0005", 1, 4),
        ),
    ),
    (
        "coaching_session",
        "coaching_session_field_coverage_assurance",
        (
            "status records filled_agent filled_coach filled_topic "
            "filled_scheduled_at filled_completed_at filled_outcome"
        ),
        (("completed", 4, 4, 4, 4, 4, 0, 0), ("scheduled", 5, 5, 5, 5, 5, 0, 0)),
    ),
    (
        "coaching_session",
        "coaching_session_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_coach unlinked_coach targets_coach"
        ),
        (("completed", 4, 2, 4, 0, 4, 4, 0, 4), ("scheduled", 5, 2, 5, 0, 5, 5, 0, 5)),
    ),
    (
        "coaching_session",
        "coaching_session_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "completed",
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
