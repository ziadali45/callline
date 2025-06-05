"""Profile depth tests for the scheduling group: exact profile ledgers."""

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

ENTITIES = group_entities("scheduling")
PINNED = "2026-01-15T10:00:00+00:00"


def test_scheduling_profile_reports_registered(store):
    names = profile_reports("scheduling")
    assert len(names) == len(ENTITIES) * 6 - 0
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_scheduling_profile_reports_empty_quiet(store):
    for name in profile_reports("scheduling"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    ("shift", {"status": "scheduled", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "shift_swap",
        {
            "status": "requested",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_reason": 0,
            "missing_reason": 1,
        },
    ),
    (
        "absence",
        {
            "status": "reported",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_notified_at": 0,
            "missing_notified_at": 1,
        },
    ),
    ("leave_request", {"status": "requested", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "overtime_request",
        {"status": "requested", "records": 1, "with_notes": 0, "without_notes": 1},
    ),
    (
        "holiday",
        {
            "status": "declared",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_site": 0,
            "missing_site": 1,
            "filled_paid": 1,
            "missing_paid": 0,
        },
    ),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_scheduling_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0
