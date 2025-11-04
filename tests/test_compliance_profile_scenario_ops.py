"""Profile scenario exact tests for the compliance group."""

from __future__ import annotations

import pytest

from harness import move_record, pin_clock, report_result, run_json

PINNED = "2026-01-15T10:00:00+00:00"
SHORT = "short compliance note"
MEDIUM = "medium compliance note with enough detail to pass forty chars"
LONG = "long compliance note " + "x" * 170

SCENARIO = [
    ("compliance_check", "scheduled", "in_progress", "CCK"),
    ("audit_finding", "open", "in_progress", "AUF"),
    ("data_request", "received", "in_progress", "DAR"),
    ("breach_incident", "reported", "contained", "BRI"),
    ("consent_record", "active", "withdrawn", "CNS"),
    ("complaint", "received", "investigating", "CPL"),
]


@pytest.mark.parametrize("entity,initial,next_status,prefix", SCENARIO)
def test_compliance_profile_scenario_exact(
    store, seeder, monkeypatch, entity, initial, next_status, prefix
):
    pin_clock(monkeypatch, PINNED)
    first = seeder.seed(entity, notes=SHORT)
    second = seeder.seed(entity, notes=MEDIUM)
    third = seeder.seed(entity, notes=LONG)
    assert [first["code"], second["code"], third["code"]] == [
        f"{prefix}-0001",
        f"{prefix}-0002",
        f"{prefix}-0003",
    ]
    if next_status is not None:
        move_record(store, entity, third, next_status)
    notes = report_result(store, f"{entity}_notes_profile")
    assert sum(row["records"] for row in notes["rows"]) == 3
    assert sum(row["empty_notes"] for row in notes["rows"]) == 0
    assert sum(row["short_notes"] for row in notes["rows"]) == 1
    assert sum(row["medium_notes"] for row in notes["rows"]) == 1
    assert sum(row["long_notes"] for row in notes["rows"]) == 1
    assert sum(row["note_chars"] for row in notes["rows"]) == (len(SHORT) + len(MEDIUM) + len(LONG))
    assert max(row["longest_note"] for row in notes["rows"]) == len(LONG)
    span = report_result(store, f"{entity}_code_span_profile")
    assert sum(row["records"] for row in span["rows"]) == 3
    assert sum(row["gaps"] for row in span["rows"]) == 0
    assert min(row["first_number"] for row in span["rows"]) == 1
    assert max(row["last_number"] for row in span["rows"]) == 3
    weekday = report_result(store, f"{entity}_weekday_profile")
    assert sum(row["records"] for row in weekday["rows"]) == 3
    assert all(row["weekday"] == 4 for row in weekday["rows"])
    assert sum(row["share_bp"] for row in weekday["rows"]) == 9999
    lifecycle = report_result(store, f"{entity}_lifecycle_profile2")
    assert sum(row["records"] for row in lifecycle["rows"]) == 3
    assert sum(row["codes"] for row in lifecycle["rows"]) == 3
    assert sum(row["note_chars"] for row in lifecycle["rows"]) == (
        len(SHORT) + len(MEDIUM) + len(LONG)
    )
    by_status = {row["status"]: row["records"] for row in lifecycle["rows"]}
    if next_status is None:
        assert by_status == {initial: 3}
    else:
        assert by_status == {initial: 2, next_status: 1}
    freshness = report_result(store, f"{entity}_freshness_profile", as_of="2026-01-22")
    assert sum(row["within_week"] for row in freshness["rows"]) == 3
    assert sum(row["stale"] for row in freshness["rows"]) == 0
    assert freshness["alerts"] == 0
    completeness = report_result(store, f"{entity}_completeness_profile")
    assert sum(row["with_notes"] for row in completeness["rows"]) == 3
    assert sum(row["without_notes"] for row in completeness["rows"]) == 0


@pytest.mark.parametrize("entity,initial,next_status,prefix", SCENARIO)
def test_compliance_profile_scenario_cli_exact(
    db_path, capsys, entity, initial, next_status, prefix
):
    code, payload, _ = run_json(db_path, capsys, "report", f"{entity}_notes_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", f"{entity}_lifecycle_profile2")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(
        db_path,
        capsys,
        "report",
        f"{entity}_freshness_profile",
        "--as-of",
        "2026-01-15",
    )
    assert code == 0 and payload["alerts"] == 0
