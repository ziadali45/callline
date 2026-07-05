"""Control variant2 literal scenario tables for the quality group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "qa_criterion",
        "qa_criterion_choice_mix_control",
        "status records choices_declared",
        (("active", 3, 0), ("draft", 4, 0)),
    ),
    (
        "qa_criterion",
        "qa_criterion_numeric_span_control",
        "status records total_weight span_weight zero_weight missing_weight",
        (("active", 3, 3, 0, 0, 0), ("draft", 4, 4, 0, 0, 0)),
    ),
    (
        "qa_criterion",
        "qa_criterion_date_window_control",
        "status records dated_fields",
        (("active", 3, 0), ("draft", 4, 0)),
    ),
    (
        "qa_criterion",
        "qa_criterion_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 3, 3, 0, 6, 6, 0), ("draft", 4, 4, 0, 6, 6, 0)),
    ),
    (
        "qa_criterion",
        "qa_criterion_ref_status_mix_control",
        "status records refs_declared",
        (("active", 3, 0), ("draft", 4, 0)),
    ),
    (
        "qa_criterion",
        "qa_criterion_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 3, 3, 0, 0, 0, 0), ("draft", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_choice_mix_control",
        "status records choices_declared",
        (("draft", 4, 0), ("submitted", 3, 0)),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_numeric_span_control",
        "status records total_score span_score zero_score missing_score",
        (("draft", 4, 4, 0, 0, 0), ("submitted", 3, 3, 0, 0, 0)),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("draft", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("submitted", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 4, 4, 0, 1, 1, 0), ("submitted", 3, 3, 0, 1, 2, 0)),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_ref_status_mix_control",
        "status agent_status records targets",
        (("draft", "applicant", 4, 4), ("submitted", "applicant", 3, 3)),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 4, 4, 0, 0, 0, 0), ("submitted", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "coaching_session",
        "coaching_session_choice_mix_control",
        "status records choices_declared",
        (("completed", 3, 0), ("scheduled", 4, 0)),
    ),
    (
        "coaching_session",
        "coaching_session_numeric_span_control",
        "status records",
        (("completed", 3), ("scheduled", 4)),
    ),
    (
        "coaching_session",
        "coaching_session_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("completed", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("scheduled", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "coaching_session",
        "coaching_session_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("completed", 3, 3, 0, 1, 2, 0), ("scheduled", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "coaching_session",
        "coaching_session_ref_status_mix_control",
        "status agent_status records targets",
        (("completed", "applicant", 3, 3), ("scheduled", "applicant", 4, 4)),
    ),
    (
        "coaching_session",
        "coaching_session_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("completed", 3, 3, 0, 0, 0, 0), ("scheduled", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "training_course",
        "training_course_choice_mix_control",
        "status records choices_declared",
        (("draft", 4, 0), ("open", 3, 0)),
    ),
    (
        "training_course",
        "training_course_numeric_span_control",
        (
            "status records total_duration_hours span_duration_hours "
            "zero_duration_hours missing_duration_hours total_capacity "
            "span_capacity zero_capacity missing_capacity"
        ),
        (("draft", 4, 4, 0, 0, 0, 40, 0, 0, 0), ("open", 3, 3, 0, 0, 0, 30, 0, 0, 0)),
    ),
    (
        "training_course",
        "training_course_date_window_control",
        "status records dated_fields",
        (("draft", 4, 0), ("open", 3, 0)),
    ),
    (
        "training_course",
        "training_course_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 4, 4, 0, 6, 6, 0), ("open", 3, 3, 0, 6, 6, 0)),
    ),
    (
        "training_course",
        "training_course_ref_status_mix_control",
        "status skill_status records targets",
        (("draft", None, 4, 0), ("open", None, 3, 0)),
    ),
    (
        "training_course",
        "training_course_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 4, 4, 0, 0, 0, 0), ("open", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "training_enrollment",
        "training_enrollment_choice_mix_control",
        "status records choices_declared",
        (("attending", 3, 0), ("enrolled", 4, 0)),
    ),
    (
        "training_enrollment",
        "training_enrollment_numeric_span_control",
        "status records total_score span_score zero_score missing_score",
        (("attending", 3, 0, 0, 0, 3), ("enrolled", 4, 0, 0, 0, 4)),
    ),
    (
        "training_enrollment",
        "training_enrollment_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("attending", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("enrolled", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "training_enrollment",
        "training_enrollment_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("attending", 3, 3, 0, 1, 1, 0), ("enrolled", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "training_enrollment",
        "training_enrollment_ref_status_mix_control",
        "status course_status records targets",
        (("attending", "draft", 3, 3), ("enrolled", "draft", 4, 4)),
    ),
    (
        "training_enrollment",
        "training_enrollment_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("attending", 3, 3, 0, 0, 0, 0), ("enrolled", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "performance_review",
        "performance_review_choice_mix_control",
        "status records choices_declared",
        (("draft", 4, 0), ("shared", 3, 0)),
    ),
    (
        "performance_review",
        "performance_review_numeric_span_control",
        "status records total_rating span_rating zero_rating missing_rating",
        (("draft", 4, 8, 0, 0, 0), ("shared", 3, 6, 0, 0, 0)),
    ),
    (
        "performance_review",
        "performance_review_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("draft", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("shared", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "performance_review",
        "performance_review_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 4, 4, 0, 1, 1, 0), ("shared", 3, 3, 0, 1, 2, 0)),
    ),
    (
        "performance_review",
        "performance_review_ref_status_mix_control",
        "status agent_status records targets",
        (("draft", "applicant", 4, 4), ("shared", "applicant", 3, 3)),
    ),
    (
        "performance_review",
        "performance_review_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 4, 4, 0, 0, 0, 0), ("shared", 3, 3, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant2_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 2, case)
