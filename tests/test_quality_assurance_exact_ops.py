"""Assurance exact literal scenario tables for the quality group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "qa_criterion",
        "qa_criterion_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 1, 1, 0, "QAC-0003", "QAC-0003", 1, 0),
            ("draft", 2, 2, 0, "QAC-0001", "QAC-0002", 0, 2),
        ),
        0,
    ),
    (
        "qa_criterion",
        "qa_criterion_field_coverage_assurance",
        {},
        (
            "status records filled_name filled_category filled_weight "
            "filled_critical filled_description"
        ),
        (("active", 1, 1, 1, 1, 1, 0), ("draft", 2, 2, 2, 2, 2, 0)),
        0,
    ),
    (
        "qa_criterion",
        "qa_criterion_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "qa_criterion",
        "qa_criterion_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "qa_evaluation",
        "qa_evaluation_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("draft", 2, 2, 0, "QAE-0001", "QAE-0002", 0, 2),
            ("submitted", 1, 1, 0, "QAE-0003", "QAE-0003", 1, 0),
        ),
        0,
    ),
    (
        "qa_evaluation",
        "qa_evaluation_field_coverage_assurance",
        {},
        (
            "status records filled_agent filled_evaluator filled_call filled_score "
            "filled_evaluated_at filled_notes_summary"
        ),
        (("draft", 2, 2, 2, 0, 2, 2, 0), ("submitted", 1, 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "qa_evaluation",
        "qa_evaluation_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_agent unlinked_agent targets_agent "
            "linked_evaluator unlinked_evaluator targets_evaluator linked_call "
            "unlinked_call targets_call"
        ),
        (
            ("draft", 2, 3, 2, 0, 2, 2, 0, 2, 0, 2, 0),
            ("submitted", 1, 3, 1, 0, 1, 1, 0, 1, 0, 1, 0),
        ),
        0,
    ),
    (
        "qa_evaluation",
        "qa_evaluation_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "submitted",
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
    (
        "coaching_session",
        "coaching_session_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("completed", 1, 1, 0, "COA-0003", "COA-0003", 1, 0),
            ("scheduled", 2, 2, 0, "COA-0001", "COA-0002", 0, 2),
        ),
        0,
    ),
    (
        "coaching_session",
        "coaching_session_field_coverage_assurance",
        {},
        (
            "status records filled_agent filled_coach filled_topic "
            "filled_scheduled_at filled_completed_at filled_outcome"
        ),
        (("completed", 1, 1, 1, 1, 1, 0, 0), ("scheduled", 2, 2, 2, 2, 2, 0, 0)),
        0,
    ),
    (
        "coaching_session",
        "coaching_session_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_agent unlinked_agent targets_agent "
            "linked_coach unlinked_coach targets_coach"
        ),
        (("completed", 1, 2, 1, 0, 1, 1, 0, 1), ("scheduled", 2, 2, 2, 0, 2, 2, 0, 2)),
        0,
    ),
    (
        "coaching_session",
        "coaching_session_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "completed",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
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
        "training_course",
        "training_course_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("draft", 2, 2, 0, "TRC-0001", "TRC-0002", 0, 2),
            ("open", 1, 1, 0, "TRC-0003", "TRC-0003", 1, 0),
        ),
        0,
    ),
    (
        "training_course",
        "training_course_field_coverage_assurance",
        {},
        (
            "status records filled_name filled_category filled_duration_hours "
            "filled_capacity filled_skill"
        ),
        (("draft", 2, 2, 2, 2, 2, 0), ("open", 1, 1, 1, 1, 1, 0)),
        0,
    ),
    (
        "training_course",
        "training_course_ref_integrity_assurance",
        {},
        "status records refs_declared linked_skill unlinked_skill targets_skill",
        (("draft", 2, 1, 0, 2, 0), ("open", 1, 1, 0, 1, 0)),
        0,
    ),
    (
        "training_course",
        "training_course_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("open", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "training_enrollment",
        "training_enrollment_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("attending", 1, 1, 0, "TRE-0003", "TRE-0003", 1, 0),
            ("enrolled", 2, 2, 0, "TRE-0001", "TRE-0002", 0, 2),
        ),
        0,
    ),
    (
        "training_enrollment",
        "training_enrollment_field_coverage_assurance",
        {},
        "status records filled_course filled_agent filled_enrolled_on filled_score",
        (("attending", 1, 1, 1, 1, 0), ("enrolled", 2, 2, 2, 2, 0)),
        0,
    ),
    (
        "training_enrollment",
        "training_enrollment_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_course unlinked_course "
            "targets_course linked_agent unlinked_agent targets_agent"
        ),
        (("attending", 1, 2, 1, 0, 1, 1, 0, 1), ("enrolled", 2, 2, 2, 0, 2, 2, 0, 2)),
        0,
    ),
    (
        "training_enrollment",
        "training_enrollment_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "attending",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "enrolled",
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
        "performance_review",
        "performance_review_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("draft", 2, 2, 0, "PRV-0001", "PRV-0002", 0, 2),
            ("shared", 1, 1, 0, "PRV-0003", "PRV-0003", 1, 0),
        ),
        0,
    ),
    (
        "performance_review",
        "performance_review_field_coverage_assurance",
        {},
        (
            "status records filled_agent filled_reviewer filled_period_start "
            "filled_period_end filled_rating"
        ),
        (("draft", 2, 2, 2, 2, 2, 2), ("shared", 1, 1, 1, 1, 1, 1)),
        0,
    ),
    (
        "performance_review",
        "performance_review_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_agent unlinked_agent targets_agent "
            "linked_reviewer unlinked_reviewer targets_reviewer"
        ),
        (("draft", 2, 2, 2, 0, 2, 2, 0, 2), ("shared", 1, 2, 1, 0, 1, 1, 0, 1)),
        0,
    ),
    (
        "performance_review",
        "performance_review_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("shared", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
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
