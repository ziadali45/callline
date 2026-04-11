"""Control exact literal scenario tables for the quality group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "qa_criterion",
        "qa_criterion_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "qa_criterion",
        "qa_criterion_numeric_span_control",
        {},
        "status records total_weight span_weight zero_weight missing_weight",
        (("active", 1, 1, 0, 0, 0), ("draft", 2, 2, 0, 0, 0)),
        0,
    ),
    (
        "qa_criterion",
        "qa_criterion_date_window_control",
        {},
        "status records dated_fields",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "qa_criterion",
        "qa_criterion_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 1, 1, 0, 6, 6, 0), ("draft", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "qa_criterion",
        "qa_criterion_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "qa_criterion",
        "qa_criterion_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 1, 1, 0, 0, 0, 0), ("draft", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "qa_evaluation",
        "qa_evaluation_choice_mix_control",
        {},
        "status records choices_declared",
        (("draft", 2, 0), ("submitted", 1, 0)),
        0,
    ),
    (
        "qa_evaluation",
        "qa_evaluation_numeric_span_control",
        {},
        "status records total_score span_score zero_score missing_score",
        (("draft", 2, 2, 0, 0, 0), ("submitted", 1, 1, 0, 0, 0)),
        0,
    ),
    (
        "qa_evaluation",
        "qa_evaluation_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("draft", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("submitted", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "qa_evaluation",
        "qa_evaluation_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("draft", 2, 2, 0, 1, 1, 0), ("submitted", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "qa_evaluation",
        "qa_evaluation_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("draft", "applicant", 2, 2), ("submitted", "applicant", 1, 1)),
        0,
    ),
    (
        "qa_evaluation",
        "qa_evaluation_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("draft", 2, 2, 0, 0, 0, 0), ("submitted", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "coaching_session",
        "coaching_session_choice_mix_control",
        {},
        "status records choices_declared",
        (("completed", 1, 0), ("scheduled", 2, 0)),
        0,
    ),
    (
        "coaching_session",
        "coaching_session_numeric_span_control",
        {},
        "status records",
        (("completed", 1), ("scheduled", 2)),
        0,
    ),
    (
        "coaching_session",
        "coaching_session_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("completed", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("scheduled", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "coaching_session",
        "coaching_session_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("completed", 1, 1, 0, 1, 1, 0), ("scheduled", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "coaching_session",
        "coaching_session_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("completed", "applicant", 1, 1), ("scheduled", "applicant", 2, 2)),
        0,
    ),
    (
        "coaching_session",
        "coaching_session_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("completed", 1, 1, 0, 0, 0, 0), ("scheduled", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "training_course",
        "training_course_choice_mix_control",
        {},
        "status records choices_declared",
        (("draft", 2, 0), ("open", 1, 0)),
        0,
    ),
    (
        "training_course",
        "training_course_numeric_span_control",
        {},
        (
            "status records total_duration_hours span_duration_hours "
            "zero_duration_hours missing_duration_hours total_capacity "
            "span_capacity zero_capacity missing_capacity"
        ),
        (("draft", 2, 2, 0, 0, 0, 20, 0, 0, 0), ("open", 1, 1, 0, 0, 0, 10, 0, 0, 0)),
        0,
    ),
    (
        "training_course",
        "training_course_date_window_control",
        {},
        "status records dated_fields",
        (("draft", 2, 0), ("open", 1, 0)),
        0,
    ),
    (
        "training_course",
        "training_course_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("draft", 2, 2, 0, 6, 6, 0), ("open", 1, 1, 0, 6, 6, 0)),
        0,
    ),
    (
        "training_course",
        "training_course_ref_status_mix_control",
        {},
        "status skill_status records targets",
        (("draft", None, 2, 0), ("open", None, 1, 0)),
        0,
    ),
    (
        "training_course",
        "training_course_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("draft", 2, 2, 0, 0, 0, 0), ("open", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "training_enrollment",
        "training_enrollment_choice_mix_control",
        {},
        "status records choices_declared",
        (("attending", 1, 0), ("enrolled", 2, 0)),
        0,
    ),
    (
        "training_enrollment",
        "training_enrollment_numeric_span_control",
        {},
        "status records total_score span_score zero_score missing_score",
        (("attending", 1, 0, 0, 0, 1), ("enrolled", 2, 0, 0, 0, 2)),
        0,
    ),
    (
        "training_enrollment",
        "training_enrollment_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("attending", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("enrolled", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "training_enrollment",
        "training_enrollment_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("attending", 1, 1, 0, 1, 1, 0), ("enrolled", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "training_enrollment",
        "training_enrollment_ref_status_mix_control",
        {},
        "status course_status records targets",
        (("attending", "draft", 1, 1), ("enrolled", "draft", 2, 2)),
        0,
    ),
    (
        "training_enrollment",
        "training_enrollment_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("attending", 1, 1, 0, 0, 0, 0), ("enrolled", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "performance_review",
        "performance_review_choice_mix_control",
        {},
        "status records choices_declared",
        (("draft", 2, 0), ("shared", 1, 0)),
        0,
    ),
    (
        "performance_review",
        "performance_review_numeric_span_control",
        {},
        "status records total_rating span_rating zero_rating missing_rating",
        (("draft", 2, 4, 0, 0, 0), ("shared", 1, 2, 0, 0, 0)),
        0,
    ),
    (
        "performance_review",
        "performance_review_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("draft", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("shared", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "performance_review",
        "performance_review_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("draft", 2, 2, 0, 1, 1, 0), ("shared", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "performance_review",
        "performance_review_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("draft", "applicant", 2, 2), ("shared", "applicant", 1, 1)),
        0,
    ),
    (
        "performance_review",
        "performance_review_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("draft", 2, 2, 0, 0, 0, 0), ("shared", 1, 1, 0, 0, 0, 0)),
        0,
    ),
]


def seed_control_exact(store, seeder, entity):
    notes = ("alpha note", "beta", "")
    records = [seeder.seed(entity, notes=note) for note in notes]
    targets = list(ENTITIES[entity].transitions.get(records[0]["status"], ()))
    if targets:
        move_record(store, entity, records[2], targets[0])
        pass
    return records


@pytest.mark.parametrize("entity,name,params,columns,rows,alerts", CASES)
def test_control_exact_literal(
    store, seeder, monkeypatch, entity, name, params, columns, rows, alerts
):
    pin_clock(monkeypatch, PINNED)
    seed_control_exact(store, seeder, entity)
    result = report_result(store, name, **params)
    expect_rows(result, columns, *rows)
    assert result["alerts"] == alerts
