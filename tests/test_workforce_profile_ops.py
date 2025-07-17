"""Profile depth tests for the workforce group: exact profile ledgers."""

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

ENTITIES = group_entities("workforce")
PINNED = "2026-01-15T10:00:00+00:00"


def test_workforce_profile_reports_registered(store):
    names = profile_reports("workforce")
    assert len(names) == len(ENTITIES) * 6 - 1
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_workforce_profile_reports_empty_quiet(store):
    for name in profile_reports("workforce"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    ("forecast", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("staffing_plan", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "adherence_event",
        {
            "status": "recorded",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_shift": 0,
            "missing_shift": 1,
        },
    ),
    (
        "aux_code",
        {
            "status": "active",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_paid": 1,
            "missing_paid": 0,
        },
    ),
    (
        "break_entry",
        {
            "status": "open",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_ended_at": 0,
            "missing_ended_at": 1,
        },
    ),
    ("service_snapshot", {"status": "captured", "records": 1, "with_notes": 0, "without_notes": 1}),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_workforce_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0
