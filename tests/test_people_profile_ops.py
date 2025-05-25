"""Profile depth tests for the people group: exact profile ledgers."""

from __future__ import annotations

import pytest

from harness import (
    group_entities,
    pin_clock,
    profile_reports,
    report_result,
)

ENTITIES = group_entities("people")
PINNED = "2026-01-15T10:00:00+00:00"


def test_people_profile_reports_registered(store):
    names = profile_reports("people")
    assert len(names) == len(ENTITIES) * 6 - 1
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_people_profile_reports_empty_quiet(store):
    for name in profile_reports("people"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    (
        "agent",
        {
            "status": "applicant",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_site": 0,
            "missing_site": 1,
        },
    ),
    (
        "team",
        {
            "status": "forming",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_queue": 0,
            "missing_queue": 1,
            "filled_location": 0,
            "missing_location": 1,
        },
    ),
    ("team_member", {"status": "active", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "agent_skill",
        {
            "status": "active",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_certified_on": 0,
            "missing_certified_on": 1,
            "filled_expires_on": 0,
            "missing_expires_on": 1,
        },
    ),
    ("shift_pattern", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "roster_entry",
        {
            "status": "planned",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_queue": 0,
            "missing_queue": 1,
        },
    ),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_people_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0
