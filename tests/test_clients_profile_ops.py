"""Profile depth tests for the clients group: exact profile ledgers."""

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

ENTITIES = group_entities("clients")
PINNED = "2026-01-15T10:00:00+00:00"


def test_clients_profile_reports_registered(store):
    names = profile_reports("clients")
    assert len(names) == len(ENTITIES) * 6 - 1
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_clients_profile_reports_empty_quiet(store):
    for name in profile_reports("clients"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    (
        "client",
        {
            "status": "prospect",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_contact_name": 0,
            "missing_contact_name": 1,
            "filled_contact_email": 0,
            "missing_contact_email": 1,
            "filled_account_manager": 0,
            "missing_account_manager": 1,
        },
    ),
    ("contract", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("rate_card", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("client_invoice", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("invoice_line", {"status": "open", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("credit_note", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_clients_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0
