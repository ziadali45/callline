"""Assurance variant2 literal scenario tables for the quality group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "qa_criterion",
        "qa_criterion_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 3, 3, 0, "QAC-0005", "QAC-0007", 1, 2),
            ("draft", 4, 4, 0, "QAC-0001", "QAC-0004", 1, 3),
        ),
    ),
    (
        "qa_criterion",
        "qa_criterion_field_coverage_assurance",
        (
            "status records filled_name filled_category filled_weight "
            "filled_critical filled_description"
        ),
        (("active", 3, 3, 3, 3, 3, 0), ("draft", 4, 4, 4, 4, 4, 0)),
    ),
    (
        "qa_criterion",
        "qa_criterion_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 3, 0), ("draft", 4, 0)),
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
            ("active", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 4, 4, 0, "QAE-0001", "QAE-0004", 1, 3),
            ("submitted", 3, 3, 0, "QAE-0005", "QAE-0007", 1, 2),
        ),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_field_coverage_assurance",
        (
            "status records filled_agent filled_evaluator filled_call "
            "filled_score filled_evaluated_at filled_notes_summary"
        ),
        (("draft", 4, 4, 4, 0, 4, 4, 0), ("submitted", 3, 3, 3, 0, 3, 3, 0)),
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
            ("draft", 4, 3, 4, 0, 4, 4, 0, 4, 0, 4, 0),
            ("submitted", 3, 3, 3, 0, 3, 3, 0, 3, 0, 3, 0),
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
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "submitted",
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
        "coaching_session",
        "coaching_session_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("completed", 3, 3, 0, "COA-0005", "COA-0007", 1, 2),
            ("scheduled", 4, 4, 0, "COA-0001", "COA-0004", 1, 3),
        ),
    ),
    (
        "coaching_session",
        "coaching_session_field_coverage_assurance",
        (
            "status records filled_agent filled_coach filled_topic "
            "filled_scheduled_at filled_completed_at filled_outcome"
        ),
        (("completed", 3, 3, 3, 3, 3, 0, 0), ("scheduled", 4, 4, 4, 4, 4, 0, 0)),
    ),
    (
        "coaching_session",
        "coaching_session_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_coach unlinked_coach targets_coach"
        ),
        (("completed", 3, 2, 3, 0, 3, 3, 0, 3), ("scheduled", 4, 2, 4, 0, 4, 4, 0, 4)),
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
        "training_course",
        "training_course_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 4, 4, 0, "TRC-0001", "TRC-0004", 1, 3),
            ("open", 3, 3, 0, "TRC-0005", "TRC-0007", 1, 2),
        ),
    ),
    (
        "training_course",
        "training_course_field_coverage_assurance",
        (
            "status records filled_name filled_category "
            "filled_duration_hours filled_capacity filled_skill"
        ),
        (("draft", 4, 4, 4, 4, 4, 0), ("open", 3, 3, 3, 3, 3, 0)),
    ),
    (
        "training_course",
        "training_course_ref_integrity_assurance",
        "status records refs_declared linked_skill unlinked_skill targets_skill",
        (("draft", 4, 1, 0, 4, 0), ("open", 3, 1, 0, 3, 0)),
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
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("open", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "training_enrollment",
        "training_enrollment_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("attending", 3, 3, 0, "TRE-0005", "TRE-0007", 1, 2),
            ("enrolled", 4, 4, 0, "TRE-0001", "TRE-0004", 1, 3),
        ),
    ),
    (
        "training_enrollment",
        "training_enrollment_field_coverage_assurance",
        ("status records filled_course filled_agent filled_enrolled_on filled_score"),
        (("attending", 3, 3, 3, 3, 0), ("enrolled", 4, 4, 4, 4, 0)),
    ),
    (
        "training_enrollment",
        "training_enrollment_ref_integrity_assurance",
        (
            "status records refs_declared linked_course unlinked_course "
            "targets_course linked_agent unlinked_agent targets_agent"
        ),
        (("attending", 3, 2, 3, 0, 3, 3, 0, 3), ("enrolled", 4, 2, 4, 0, 4, 4, 0, 4)),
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
                "enrolled",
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
        "performance_review",
        "performance_review_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 4, 4, 0, "PRV-0001", "PRV-0004", 1, 3),
            ("shared", 3, 3, 0, "PRV-0005", "PRV-0007", 1, 2),
        ),
    ),
    (
        "performance_review",
        "performance_review_field_coverage_assurance",
        (
            "status records filled_agent filled_reviewer "
            "filled_period_start filled_period_end filled_rating"
        ),
        (("draft", 4, 4, 4, 4, 4, 4), ("shared", 3, 3, 3, 3, 3, 3)),
    ),
    (
        "performance_review",
        "performance_review_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_reviewer unlinked_reviewer "
            "targets_reviewer"
        ),
        (("draft", 4, 2, 4, 0, 4, 4, 0, 4), ("shared", 3, 2, 3, 0, 3, 3, 0, 3)),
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
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("shared", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant2_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 2, case)
