"""Assurance variant literal scenario tables for the quality group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "qa_criterion",
        "qa_criterion_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 2, 2, 0, "QAC-0004", "QAC-0005", 1, 1),
            ("draft", 3, 3, 0, "QAC-0001", "QAC-0003", 0, 3),
        ),
    ),
    (
        "qa_criterion",
        "qa_criterion_field_coverage_assurance",
        (
            "status records filled_name filled_category filled_weight "
            "filled_critical filled_description"
        ),
        (("active", 2, 2, 2, 2, 2, 0), ("draft", 3, 3, 3, 3, 3, 0)),
    ),
    (
        "qa_criterion",
        "qa_criterion_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 2, 0), ("draft", 3, 0)),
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
            ("active", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 3, 3, 0, "QAE-0001", "QAE-0003", 0, 3),
            ("submitted", 2, 2, 0, "QAE-0004", "QAE-0005", 1, 1),
        ),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_field_coverage_assurance",
        (
            "status records filled_agent filled_evaluator filled_call "
            "filled_score filled_evaluated_at filled_notes_summary"
        ),
        (("draft", 3, 3, 3, 0, 3, 3, 0), ("submitted", 2, 2, 2, 0, 2, 2, 0)),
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
            ("draft", 3, 3, 3, 0, 3, 3, 0, 3, 0, 3, 0),
            ("submitted", 2, 3, 2, 0, 2, 2, 0, 2, 0, 2, 0),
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
            ("draft", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "submitted",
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
    (
        "coaching_session",
        "coaching_session_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("completed", 2, 2, 0, "COA-0004", "COA-0005", 1, 1),
            ("scheduled", 3, 3, 0, "COA-0001", "COA-0003", 0, 3),
        ),
    ),
    (
        "coaching_session",
        "coaching_session_field_coverage_assurance",
        (
            "status records filled_agent filled_coach filled_topic "
            "filled_scheduled_at filled_completed_at filled_outcome"
        ),
        (("completed", 2, 2, 2, 2, 2, 0, 0), ("scheduled", 3, 3, 3, 3, 3, 0, 0)),
    ),
    (
        "coaching_session",
        "coaching_session_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_coach unlinked_coach targets_coach"
        ),
        (("completed", 2, 2, 2, 0, 2, 2, 0, 2), ("scheduled", 3, 2, 3, 0, 3, 3, 0, 3)),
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
        "training_course",
        "training_course_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 3, 3, 0, "TRC-0001", "TRC-0003", 0, 3),
            ("open", 2, 2, 0, "TRC-0004", "TRC-0005", 1, 1),
        ),
    ),
    (
        "training_course",
        "training_course_field_coverage_assurance",
        (
            "status records filled_name filled_category "
            "filled_duration_hours filled_capacity filled_skill"
        ),
        (("draft", 3, 3, 3, 3, 3, 0), ("open", 2, 2, 2, 2, 2, 0)),
    ),
    (
        "training_course",
        "training_course_ref_integrity_assurance",
        "status records refs_declared linked_skill unlinked_skill targets_skill",
        (("draft", 3, 1, 0, 3, 0), ("open", 2, 1, 0, 2, 0)),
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
            ("draft", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("open", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "training_enrollment",
        "training_enrollment_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("attending", 2, 2, 0, "TRE-0004", "TRE-0005", 1, 1),
            ("enrolled", 3, 3, 0, "TRE-0001", "TRE-0003", 0, 3),
        ),
    ),
    (
        "training_enrollment",
        "training_enrollment_field_coverage_assurance",
        ("status records filled_course filled_agent filled_enrolled_on filled_score"),
        (("attending", 2, 2, 2, 2, 0), ("enrolled", 3, 3, 3, 3, 0)),
    ),
    (
        "training_enrollment",
        "training_enrollment_ref_integrity_assurance",
        (
            "status records refs_declared linked_course unlinked_course "
            "targets_course linked_agent unlinked_agent targets_agent"
        ),
        (("attending", 2, 2, 2, 0, 2, 2, 0, 2), ("enrolled", 3, 2, 3, 0, 3, 3, 0, 3)),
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
                "enrolled",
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
        "performance_review",
        "performance_review_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 3, 3, 0, "PRV-0001", "PRV-0003", 0, 3),
            ("shared", 2, 2, 0, "PRV-0004", "PRV-0005", 1, 1),
        ),
    ),
    (
        "performance_review",
        "performance_review_field_coverage_assurance",
        (
            "status records filled_agent filled_reviewer "
            "filled_period_start filled_period_end filled_rating"
        ),
        (("draft", 3, 3, 3, 3, 3, 3), ("shared", 2, 2, 2, 2, 2, 2)),
    ),
    (
        "performance_review",
        "performance_review_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_reviewer unlinked_reviewer "
            "targets_reviewer"
        ),
        (("draft", 3, 2, 3, 0, 3, 3, 0, 3), ("shared", 2, 2, 2, 0, 2, 2, 0, 2)),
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
            ("draft", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("shared", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, True, case)
