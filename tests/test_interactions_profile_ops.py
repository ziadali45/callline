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


FRESHNESS = [
    ("call", "queued"),
    ("interaction", "open"),
    ("callback", "scheduled"),
    ("ticket", "open"),
    ("escalation", "raised"),
    ("survey_response", "received"),
]


@pytest.mark.parametrize("entity,status", FRESHNESS)
def test_interactions_freshness_bands_exact(store, seeder, monkeypatch, entity, status):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity)
    today = report_result(store, f"{entity}_freshness_profile", as_of="2026-01-15")
    assert today["rows"] == [
        {
            "status": status,
            "records": 1,
            "today": 1,
            "within_week": 0,
            "within_month": 0,
            "within_quarter": 0,
            "stale": 0,
            "oldest_update": PINNED,
            "newest_update": PINNED,
        }
    ]
    assert today["alerts"] == 0
    stale = report_result(store, f"{entity}_freshness_profile", as_of="2026-05-01")
    assert stale["rows"][0]["stale"] == 1
    assert stale["rows"][0]["today"] == 0
    assert stale["alerts"] == 1


WEEKDAY = [
    ("call", "queued", "CAL", ["wait_seconds", "talk_seconds", "wrapup_seconds"]),
    ("interaction", "open", "INT", ["first_response_seconds"]),
    ("callback", "scheduled", "CBK", ["attempts"]),
    ("ticket", "open", "TCK", []),
    ("escalation", "raised", "ESC", ["level"]),
    ("survey_response", "received", "SUR", ["score"]),
]


@pytest.mark.parametrize("entity,status,prefix,numeric", WEEKDAY)
def test_interactions_weekday_and_code_span_exact(
    store, seeder, monkeypatch, entity, status, prefix, numeric
):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["code"] == f"{prefix}-0001"
    weekday = report_result(store, f"{entity}_weekday_profile")
    assert len(weekday["rows"]) == 1
    row = weekday["rows"][0]
    assert row["weekday"] == 4  # 2026-01-15 is a Thursday
    assert row["status"] == status and row["records"] == 1
    assert row["share_bp"] == 10000
    for name in numeric:
        assert row[f"total_{name}"] == (record[name] or 0)
        assert row[f"max_{name}"] == (record[name] or 0)
    span = report_result(store, f"{entity}_code_span_profile")
    assert span["rows"] == [
        {
            "prefix": prefix,
            "status": status,
            "records": 1,
            "first_number": 1,
            "last_number": 1,
            "gaps": 0,
            "avg_number_x10": 10,
        }
    ]


NOTES = [
    ("call", "queued"),
    ("interaction", "open"),
    ("callback", "scheduled"),
    ("ticket", "open"),
    ("escalation", "raised"),
    ("survey_response", "received"),
]


@pytest.mark.parametrize("entity,status", NOTES)
def test_interactions_notes_profile_exact(store, seeder, monkeypatch, entity, status):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity, notes="checked the interactions queue twice")
    result = report_result(store, f"{entity}_notes_profile")
    assert result["rows"] == [
        {
            "status": status,
            "records": 1,
            "empty_notes": 0,
            "short_notes": 1,
            "medium_notes": 0,
            "long_notes": 0,
            "note_chars": 36,
            "longest_note": 36,
        }
    ]
    complete = report_result(store, f"{entity}_completeness_profile")
    assert complete["rows"][0]["with_notes"] == 1
    assert complete["rows"][0]["without_notes"] == 0


REF_COVERAGE = [
    (
        "call",
        {
            "status": "queued",
            "records": 1,
            "linked_queue": 1,
            "targets_queue": 1,
            "linked_agent": 0,
            "targets_agent": 0,
            "linked_disposition": 0,
            "targets_disposition": 0,
        },
    ),
    (
        "interaction",
        {
            "status": "open",
            "records": 1,
            "linked_queue": 1,
            "targets_queue": 1,
            "linked_agent": 0,
            "targets_agent": 0,
        },
    ),
    (
        "callback",
        {
            "status": "scheduled",
            "records": 1,
            "linked_queue": 1,
            "targets_queue": 1,
            "linked_agent": 0,
            "targets_agent": 0,
        },
    ),
    (
        "ticket",
        {
            "status": "open",
            "records": 1,
            "linked_queue": 1,
            "targets_queue": 1,
            "linked_agent": 0,
            "targets_agent": 0,
        },
    ),
    (
        "escalation",
        {
            "status": "raised",
            "records": 1,
            "linked_ticket": 1,
            "targets_ticket": 1,
            "linked_raised_by": 1,
            "targets_raised_by": 1,
        },
    ),
    (
        "survey_response",
        {
            "status": "received",
            "records": 1,
            "linked_call": 0,
            "targets_call": 0,
            "linked_agent": 1,
            "targets_agent": 1,
        },
    ),
]


@pytest.mark.parametrize("entity,expected", REF_COVERAGE)
def test_interactions_ref_coverage_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity)
    result = report_result(store, f"{entity}_ref_coverage_profile")
    assert result["rows"] == [expected]


def test_call_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "call_completeness_profile")
    assert code == 0 and payload["report"] == "call_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "call_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "call_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "call_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "call_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_interaction_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "interaction_completeness_profile")
    assert code == 0 and payload["report"] == "interaction_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "interaction_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "interaction_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "interaction_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "interaction_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_callback_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "callback_completeness_profile")
    assert code == 0 and payload["report"] == "callback_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "callback_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "callback_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "callback_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "callback_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_ticket_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "ticket_completeness_profile")
    assert code == 0 and payload["report"] == "ticket_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "ticket_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "ticket_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "ticket_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "ticket_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_escalation_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "escalation_completeness_profile")
    assert code == 0 and payload["report"] == "escalation_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "escalation_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "escalation_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "escalation_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "escalation_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_survey_response_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "survey_response_completeness_profile")
    assert code == 0 and payload["report"] == "survey_response_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "survey_response_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "survey_response_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "survey_response_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "survey_response_notes_profile")
    assert code == 0 and payload["row_count"] == 0


SCENARIO = [
    "call",
    "interaction",
    "callback",
    "ticket",
    "escalation",
    "survey_response",
]


@pytest.mark.parametrize("entity", SCENARIO)
def test_interactions_profile_scenario_totals(store, seeder, monkeypatch, entity):
    pin_clock(monkeypatch, PINNED)
    first = seeder.seed(entity)
    second = seeder.seed(entity)
    assert first["code"] != second["code"]
    span = report_result(store, f"{entity}_code_span_profile")
    assert sum(row["records"] for row in span["rows"]) == 2
    assert sum(row["gaps"] for row in span["rows"]) == 0
    weekday = report_result(store, f"{entity}_weekday_profile")
    assert sum(row["records"] for row in weekday["rows"]) == 2
    assert sum(row["share_bp"] for row in weekday["rows"]) == 10000
    notes = report_result(store, f"{entity}_notes_profile")
    assert sum(row["empty_notes"] for row in notes["rows"]) == 2


def test_interactions_profile_param_refusals(store):
    refused(
        "bad_date",
        report_result,
        store,
        ENTITIES[0] + "_freshness_profile",
        as_of="not-a-date",
    )
    refused(
        "unknown_param",
        report_result,
        store,
        ENTITIES[0] + "_weekday_profile",
        bogus="x",
    )
