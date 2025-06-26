"""Profile depth tests for the quality group: exact profile ledgers."""

from __future__ import annotations

import pytest

from harness import (
    group_entities,
    pin_clock,
    profile_reports,
    refused,
    report_result,
    run_json,
)

ENTITIES = group_entities("quality")
PINNED = "2026-01-15T10:00:00+00:00"


def test_quality_profile_reports_registered(store):
    names = profile_reports("quality")
    assert len(names) == len(ENTITIES) * 6 - 1
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_quality_profile_reports_empty_quiet(store):
    for name in profile_reports("quality"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    (
        "qa_criterion",
        {
            "status": "draft",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_critical": 1,
            "missing_critical": 0,
            "filled_description": 0,
            "missing_description": 1,
        },
    ),
    (
        "qa_evaluation",
        {
            "status": "draft",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_call": 0,
            "missing_call": 1,
            "filled_notes_summary": 0,
            "missing_notes_summary": 1,
        },
    ),
    (
        "coaching_session",
        {
            "status": "scheduled",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_completed_at": 0,
            "missing_completed_at": 1,
            "filled_outcome": 0,
            "missing_outcome": 1,
        },
    ),
    (
        "training_course",
        {
            "status": "draft",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_skill": 0,
            "missing_skill": 1,
        },
    ),
    (
        "training_enrollment",
        {
            "status": "enrolled",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_score": 0,
            "missing_score": 1,
        },
    ),
    ("performance_review", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_quality_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0
