"""Profile depth tests for the facilities group: exact profile ledgers."""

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

ENTITIES = group_entities("facilities")
PINNED = "2026-01-15T10:00:00+00:00"


def test_facilities_profile_reports_registered(store):
    names = profile_reports("facilities")
    assert len(names) == len(ENTITIES) * 6 - 2
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_facilities_profile_reports_empty_quiet(store):
    for name in profile_reports("facilities"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    ("site", {"status": "planned", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "workstation",
        {
            "status": "available",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_agent": 0,
            "missing_agent": 1,
            "filled_floor": 0,
            "missing_floor": 1,
        },
    ),
    (
        "headset_asset",
        {
            "status": "in_stock",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_agent": 0,
            "missing_agent": 1,
        },
    ),
    (
        "software_license",
        {
            "status": "active",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_vendor": 0,
            "missing_vendor": 1,
        },
    ),
    (
        "vendor",
        {
            "status": "prospect",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_contact_email": 0,
            "missing_contact_email": 1,
        },
    ),
    ("purchase_order", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_facilities_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0
