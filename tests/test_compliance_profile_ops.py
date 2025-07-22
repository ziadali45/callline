"""Profile depth tests for the compliance group: exact profile ledgers."""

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

ENTITIES = group_entities("compliance")
PINNED = "2026-01-15T10:00:00+00:00"


def test_compliance_profile_reports_registered(store):
    names = profile_reports("compliance")
    assert len(names) == len(ENTITIES) * 6 - 4
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_compliance_profile_reports_empty_quiet(store):
    for name in profile_reports("compliance"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    (
        "compliance_check",
        {
            "status": "scheduled",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_evidence_ref": 0,
            "missing_evidence_ref": 1,
        },
    ),
    ("audit_finding", {"status": "open", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("data_request", {"status": "received", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "breach_incident",
        {
            "status": "reported",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_notified": 1,
            "missing_notified": 0,
        },
    ),
    (
        "consent_record",
        {
            "status": "active",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_granted": 1,
            "missing_granted": 0,
        },
    ),
    (
        "complaint",
        {
            "status": "received",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_client": 0,
            "missing_client": 1,
        },
    ),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_compliance_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0
