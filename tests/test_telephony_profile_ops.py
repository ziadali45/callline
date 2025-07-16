"""Profile depth tests for the telephony group: exact profile ledgers."""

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

ENTITIES = group_entities("telephony")
PINNED = "2026-01-15T10:00:00+00:00"


def test_telephony_profile_reports_registered(store):
    names = profile_reports("telephony")
    assert len(names) == len(ENTITIES) * 6 - 1
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_telephony_profile_reports_empty_quiet(store):
    for name in profile_reports("telephony"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    (
        "trunk",
        {
            "status": "provisioning",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_site": 0,
            "missing_site": 1,
        },
    ),
    (
        "extension",
        {
            "status": "available",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_agent": 1,
            "missing_agent": 0,
            "filled_queue": 0,
            "missing_queue": 1,
            "filled_site": 0,
            "missing_site": 1,
        },
    ),
    ("ivr_flow", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "ivr_node",
        {
            "status": "active",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_digit": 0,
            "missing_digit": 1,
        },
    ),
    (
        "recording",
        {
            "status": "stored",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_consent": 1,
            "missing_consent": 0,
        },
    ),
    ("retention_policy", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_telephony_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0
