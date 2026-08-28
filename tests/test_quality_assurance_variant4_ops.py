"""Assurance variant4 literal scenario tables for the quality group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "qa_criterion",
        "qa_criterion_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 5, 5, 0, "QAC-0007", "QAC-0011", 3, 2),
            ("draft", 6, 6, 0, "QAC-0001", "QAC-0006", 1, 5),
        ),
    ),
    (
        "qa_criterion",
        "qa_criterion_field_coverage_assurance",
        (
            "status records filled_name filled_category filled_weight "
            "filled_critical filled_description"
        ),
        (("active", 5, 5, 5, 5, 5, 0), ("draft", 6, 6, 6, 6, 6, 0)),
    ),
    (
        "qa_criterion",
        "qa_criterion_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 5, 0), ("draft", 6, 0)),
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
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 6, 6, 0, "QAE-0001", "QAE-0006", 1, 5),
            ("submitted", 5, 5, 0, "QAE-0007", "QAE-0011", 3, 2),
        ),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_field_coverage_assurance",
        (
            "status records filled_agent filled_evaluator filled_call "
            "filled_score filled_evaluated_at filled_notes_summary"
        ),
        (("draft", 6, 6, 6, 0, 6, 6, 0), ("submitted", 5, 5, 5, 0, 5, 5, 0)),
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
            ("draft", 6, 3, 6, 0, 6, 6, 0, 6, 0, 6, 0),
            ("submitted", 5, 3, 5, 0, 5, 5, 0, 5, 0, 5, 0),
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
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "submitted",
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
        "coaching_session",
        "coaching_session_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("completed", 5, 5, 0, "COA-0007", "COA-0011", 3, 2),
            ("scheduled", 6, 6, 0, "COA-0001", "COA-0006", 1, 5),
        ),
    ),
    (
        "coaching_session",
        "coaching_session_field_coverage_assurance",
        (
            "status records filled_agent filled_coach filled_topic "
            "filled_scheduled_at filled_completed_at filled_outcome"
        ),
        (("completed", 5, 5, 5, 5, 5, 0, 0), ("scheduled", 6, 6, 6, 6, 6, 0, 0)),
    ),
    (
        "coaching_session",
        "coaching_session_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_coach unlinked_coach targets_coach"
        ),
        (("completed", 5, 2, 5, 0, 5, 5, 0, 5), ("scheduled", 6, 2, 6, 0, 6, 6, 0, 6)),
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
        "training_course",
        "training_course_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 6, 6, 0, "TRC-0001", "TRC-0006", 1, 5),
            ("open", 5, 5, 0, "TRC-0007", "TRC-0011", 3, 2),
        ),
    ),
    (
        "training_course",
        "training_course_field_coverage_assurance",
        (
            "status records filled_name filled_category "
            "filled_duration_hours filled_capacity filled_skill"
        ),
        (("draft", 6, 6, 6, 6, 6, 0), ("open", 5, 5, 5, 5, 5, 0)),
    ),
    (
        "training_course",
        "training_course_ref_integrity_assurance",
        "status records refs_declared linked_skill unlinked_skill targets_skill",
        (("draft", 6, 1, 0, 6, 0), ("open", 5, 1, 0, 5, 0)),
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
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("open", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "training_enrollment",
        "training_enrollment_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("attending", 5, 5, 0, "TRE-0007", "TRE-0011", 3, 2),
            ("enrolled", 6, 6, 0, "TRE-0001", "TRE-0006", 1, 5),
        ),
    ),
    (
        "training_enrollment",
        "training_enrollment_field_coverage_assurance",
        ("status records filled_course filled_agent filled_enrolled_on filled_score"),
        (("attending", 5, 5, 5, 5, 0), ("enrolled", 6, 6, 6, 6, 0)),
    ),
    (
        "training_enrollment",
        "training_enrollment_ref_integrity_assurance",
        (
            "status records refs_declared linked_course unlinked_course "
            "targets_course linked_agent unlinked_agent targets_agent"
        ),
        (("attending", 5, 2, 5, 0, 5, 5, 0, 5), ("enrolled", 6, 2, 6, 0, 6, 6, 0, 6)),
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
                "enrolled",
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
        "performance_review",
        "performance_review_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 6, 6, 0, "PRV-0001", "PRV-0006", 1, 5),
            ("shared", 5, 5, 0, "PRV-0007", "PRV-0011", 3, 2),
        ),
    ),
    (
        "performance_review",
        "performance_review_field_coverage_assurance",
        (
            "status records filled_agent filled_reviewer "
            "filled_period_start filled_period_end filled_rating"
        ),
        (("draft", 6, 6, 6, 6, 6, 6), ("shared", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "performance_review",
        "performance_review_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_reviewer unlinked_reviewer "
            "targets_reviewer"
        ),
        (("draft", 6, 2, 6, 0, 6, 6, 0, 6), ("shared", 5, 2, 5, 0, 5, 5, 0, 5)),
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
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("shared", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant4_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 4, case)
