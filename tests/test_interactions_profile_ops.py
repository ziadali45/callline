"""Profile depth tests for the interactions group: exact profile ledgers."""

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

ENTITIES = group_entities("interactions")
PINNED = "2026-01-15T10:00:00+00:00"


def test_interactions_profile_reports_registered(store):
    names = profile_reports("interactions")
    assert len(names) == len(ENTITIES) * 6 - 0
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_interactions_profile_reports_empty_quiet(store):
    for name in profile_reports("interactions"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    (
        "call",
        {
            "status": "queued",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_agent": 0,
            "missing_agent": 1,
            "filled_disposition": 0,
            "missing_disposition": 1,
        },
    ),
    (
        "interaction",
        {
            "status": "open",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_agent": 0,
            "missing_agent": 1,
            "filled_first_response_seconds": 0,
            "missing_first_response_seconds": 1,
            "filled_resolved": 1,
            "missing_resolved": 0,
        },
    ),
    (
        "callback",
        {
            "status": "scheduled",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_agent": 0,
            "missing_agent": 1,
        },
    ),
    (
        "ticket",
        {
            "status": "open",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_agent": 0,
            "missing_agent": 1,
        },
    ),
    ("escalation", {"status": "raised", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "survey_response",
        {
            "status": "received",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_call": 0,
            "missing_call": 1,
            "filled_comment": 0,
            "missing_comment": 1,
        },
    ),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_interactions_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0
