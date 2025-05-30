"""Profile depth tests for the queues group: exact profile ledgers."""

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

ENTITIES = group_entities("queues")
PINNED = "2026-01-15T10:00:00+00:00"


def test_queues_profile_reports_registered(store):
    names = profile_reports("queues")
    assert len(names) == len(ENTITIES) * 6 - 3
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_queues_profile_reports_empty_quiet(store):
    for name in profile_reports("queues"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    (
        "queue",
        {
            "status": "planned",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_overflow_queue": 0,
            "missing_overflow_queue": 1,
        },
    ),
    (
        "skill",
        {
            "status": "draft",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_description": 0,
            "missing_description": 1,
            "filled_certification_required": 1,
            "missing_certification_required": 0,
        },
    ),
    ("queue_skill", {"status": "active", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("sla_policy", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "disposition",
        {
            "status": "active",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_requires_callback": 1,
            "missing_requires_callback": 0,
            "filled_counts_as_sale": 1,
            "missing_counts_as_sale": 0,
        },
    ),
    ("wrapup_code", {"status": "active", "records": 1, "with_notes": 0, "without_notes": 1}),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_queues_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0
