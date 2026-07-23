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
    (
        "training_course",
        "training_course_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 5, 5, 0, "TRC-0001", "TRC-0005", 1, 4),
            ("open", 4, 4, 0, "TRC-0006", "TRC-0009", 2, 2),
        ),
    ),
    (
        "training_course",
        "training_course_field_coverage_assurance",
        (
            "status records filled_name filled_category "
            "filled_duration_hours filled_capacity filled_skill"
        ),
        (("draft", 5, 5, 5, 5, 5, 0), ("open", 4, 4, 4, 4, 4, 0)),
    ),
    (
        "training_course",
        "training_course_ref_integrity_assurance",
        "status records refs_declared linked_skill unlinked_skill targets_skill",
        (("draft", 5, 1, 0, 5, 0), ("open", 4, 1, 0, 4, 0)),
    ),
    (
        "training_course",
        "training_course_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("open", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "training_enrollment",
        "training_enrollment_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("attending", 4, 4, 0, "TRE-0006", "TRE-0009", 2, 2),
            ("enrolled", 5, 5, 0, "TRE-0001", "TRE-0005", 1, 4),
        ),
    ),
    (
        "training_enrollment",
        "training_enrollment_field_coverage_assurance",
        ("status records filled_course filled_agent filled_enrolled_on filled_score"),
        (("attending", 4, 4, 4, 4, 0), ("enrolled", 5, 5, 5, 5, 0)),
    ),
    (
        "training_enrollment",
        "training_enrollment_ref_integrity_assurance",
        (
            "status records refs_declared linked_course unlinked_course "
            "targets_course linked_agent unlinked_agent targets_agent"
        ),
        (("attending", 4, 2, 4, 0, 4, 4, 0, 4), ("enrolled", 5, 2, 5, 0, 5, 5, 0, 5)),
    ),
    (
        "training_enrollment",
        "training_enrollment_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "attending",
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
                "enrolled",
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
        "performance_review",
        "performance_review_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 5, 5, 0, "PRV-0001", "PRV-0005", 1, 4),
            ("shared", 4, 4, 0, "PRV-0006", "PRV-0009", 2, 2),
        ),
    ),
    (
        "performance_review",
        "performance_review_field_coverage_assurance",
        (
            "status records filled_agent filled_reviewer "
            "filled_period_start filled_period_end filled_rating"
        ),
        (("draft", 5, 5, 5, 5, 5, 5), ("shared", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "performance_review",
        "performance_review_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_reviewer unlinked_reviewer "
            "targets_reviewer"
        ),
        (("draft", 5, 2, 5, 0, 5, 5, 0, 5), ("shared", 4, 2, 4, 0, 4, 4, 0, 4)),
    ),
    (
        "performance_review",
        "performance_review_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("shared", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
