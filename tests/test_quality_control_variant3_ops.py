"""Control variant3 literal scenario tables for the quality group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "qa_criterion",
        "qa_criterion_choice_mix_control",
        "status records choices_declared",
        (("active", 4, 0), ("draft", 5, 0)),
    ),
    (
        "qa_criterion",
        "qa_criterion_numeric_span_control",
        "status records total_weight span_weight zero_weight missing_weight",
        (("active", 4, 4, 0, 0, 0), ("draft", 5, 5, 0, 0, 0)),
    ),
    (
        "qa_criterion",
        "qa_criterion_date_window_control",
        "status records dated_fields",
        (("active", 4, 0), ("draft", 5, 0)),
    ),
    (
        "qa_criterion",
        "qa_criterion_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 4, 4, 0, 6, 6, 0), ("draft", 5, 5, 0, 6, 6, 0)),
    ),
    (
        "qa_criterion",
        "qa_criterion_ref_status_mix_control",
        "status records refs_declared",
        (("active", 4, 0), ("draft", 5, 0)),
    ),
    (
        "qa_criterion",
        "qa_criterion_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 4, 4, 0, 0, 0, 0), ("draft", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_choice_mix_control",
        "status records choices_declared",
        (("draft", 5, 0), ("submitted", 4, 0)),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_numeric_span_control",
        "status records total_score span_score zero_score missing_score",
        (("draft", 5, 5, 0, 0, 0), ("submitted", 4, 4, 0, 0, 0)),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("draft", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("submitted", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 5, 5, 0, 1, 1, 0), ("submitted", 4, 4, 0, 2, 2, 0)),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_ref_status_mix_control",
        "status agent_status records targets",
        (("draft", "applicant", 5, 5), ("submitted", "applicant", 4, 4)),
    ),
    (
        "qa_evaluation",
        "qa_evaluation_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 5, 5, 0, 0, 0, 0), ("submitted", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "coaching_session",
        "coaching_session_choice_mix_control",
        "status records choices_declared",
        (("completed", 4, 0), ("scheduled", 5, 0)),
    ),
    (
        "coaching_session",
        "coaching_session_numeric_span_control",
        "status records",
        (("completed", 4), ("scheduled", 5)),
    ),
    (
        "coaching_session",
        "coaching_session_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("completed", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("scheduled", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "coaching_session",
        "coaching_session_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("completed", 4, 4, 0, 2, 2, 0), ("scheduled", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "coaching_session",
        "coaching_session_ref_status_mix_control",
        "status agent_status records targets",
        (("completed", "applicant", 4, 4), ("scheduled", "applicant", 5, 5)),
    ),
    (
        "coaching_session",
        "coaching_session_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("completed", 4, 4, 0, 0, 0, 0), ("scheduled", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "training_course",
        "training_course_choice_mix_control",
        "status records choices_declared",
        (("draft", 5, 0), ("open", 4, 0)),
    ),
    (
        "training_course",
        "training_course_numeric_span_control",
        (
            "status records total_duration_hours span_duration_hours "
            "zero_duration_hours missing_duration_hours total_capacity "
            "span_capacity zero_capacity missing_capacity"
        ),
        (("draft", 5, 5, 0, 0, 0, 50, 0, 0, 0), ("open", 4, 4, 0, 0, 0, 40, 0, 0, 0)),
    ),
    (
        "training_course",
        "training_course_date_window_control",
        "status records dated_fields",
        (("draft", 5, 0), ("open", 4, 0)),
    ),
    (
        "training_course",
        "training_course_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 5, 5, 0, 6, 6, 0), ("open", 4, 4, 0, 6, 6, 0)),
    ),
    (
        "training_course",
        "training_course_ref_status_mix_control",
        "status skill_status records targets",
        (("draft", None, 5, 0), ("open", None, 4, 0)),
    ),
    (
        "training_course",
        "training_course_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 5, 5, 0, 0, 0, 0), ("open", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "training_enrollment",
        "training_enrollment_choice_mix_control",
        "status records choices_declared",
        (("attending", 4, 0), ("enrolled", 5, 0)),
    ),
    (
        "training_enrollment",
        "training_enrollment_numeric_span_control",
        "status records total_score span_score zero_score missing_score",
        (("attending", 4, 0, 0, 0, 4), ("enrolled", 5, 0, 0, 0, 5)),
    ),
    (
        "training_enrollment",
        "training_enrollment_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("attending", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("enrolled", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "training_enrollment",
        "training_enrollment_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("attending", 4, 4, 0, 1, 1, 0), ("enrolled", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "training_enrollment",
        "training_enrollment_ref_status_mix_control",
        "status course_status records targets",
        (("attending", "draft", 4, 4), ("enrolled", "draft", 5, 5)),
    ),
    (
        "training_enrollment",
        "training_enrollment_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("attending", 4, 4, 0, 0, 0, 0), ("enrolled", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "performance_review",
        "performance_review_choice_mix_control",
        "status records choices_declared",
        (("draft", 5, 0), ("shared", 4, 0)),
    ),
    (
        "performance_review",
        "performance_review_numeric_span_control",
        "status records total_rating span_rating zero_rating missing_rating",
        (("draft", 5, 10, 0, 0, 0), ("shared", 4, 8, 0, 0, 0)),
    ),
    (
        "performance_review",
        "performance_review_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("draft", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("shared", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "performance_review",
        "performance_review_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 5, 5, 0, 1, 1, 0), ("shared", 4, 4, 0, 2, 2, 0)),
    ),
    (
        "performance_review",
        "performance_review_ref_status_mix_control",
        "status agent_status records targets",
        (("draft", "applicant", 5, 5), ("shared", "applicant", 4, 4)),
    ),
    (
        "performance_review",
        "performance_review_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 5, 5, 0, 0, 0, 0), ("shared", 4, 4, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
