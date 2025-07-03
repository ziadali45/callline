"""Profile depth tests for the campaigns group: exact profile ledgers."""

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

ENTITIES = group_entities("campaigns")
PINNED = "2026-01-15T10:00:00+00:00"


def test_campaigns_profile_reports_registered(store):
    names = profile_reports("campaigns")
    assert len(names) == len(ENTITIES) * 6 - 1
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_campaigns_profile_reports_empty_quiet(store):
    for name in profile_reports("campaigns"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    ("campaign", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("campaign_list", {"status": "loading", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "lead",
        {
            "status": "new",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_last_attempt_at": 0,
            "missing_last_attempt_at": 1,
        },
    ),
    ("lead_attempt", {"status": "recorded", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "script",
        {
            "status": "draft",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_queue": 0,
            "missing_queue": 1,
            "filled_approved_by": 0,
            "missing_approved_by": 1,
        },
    ),
    ("knowledge_article", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_campaigns_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0
