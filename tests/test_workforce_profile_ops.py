"""Profile depth tests for the workforce group: exact profile ledgers."""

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

ENTITIES = group_entities("workforce")
PINNED = "2026-01-15T10:00:00+00:00"


def test_workforce_profile_reports_registered(store):
    names = profile_reports("workforce")
    assert len(names) == len(ENTITIES) * 6 - 1
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_workforce_profile_reports_empty_quiet(store):
    for name in profile_reports("workforce"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    ("forecast", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("staffing_plan", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "adherence_event",
        {
            "status": "recorded",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_shift": 0,
            "missing_shift": 1,
        },
    ),
    (
        "aux_code",
        {
            "status": "active",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_paid": 1,
            "missing_paid": 0,
        },
    ),
    (
        "break_entry",
        {
            "status": "open",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_ended_at": 0,
            "missing_ended_at": 1,
        },
    ),
    ("service_snapshot", {"status": "captured", "records": 1, "with_notes": 0, "without_notes": 1}),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_workforce_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0


FRESHNESS = [
    ("forecast", "draft"),
    ("staffing_plan", "draft"),
    ("adherence_event", "recorded"),
    ("aux_code", "active"),
    ("break_entry", "open"),
    ("service_snapshot", "captured"),
]


@pytest.mark.parametrize("entity,status", FRESHNESS)
def test_workforce_freshness_bands_exact(store, seeder, monkeypatch, entity, status):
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
    ("forecast", "draft", "FOR", ["expected_contacts", "expected_aht_seconds"]),
    ("staffing_plan", "draft", "STF", ["required_agents", "planned_agents", "shrinkage_pct"]),
    ("adherence_event", "recorded", "ADH", ["minutes"]),
    ("aux_code", "active", "AUX", ["max_minutes"]),
    ("break_entry", "open", "BRK", ["minutes"]),
    (
        "service_snapshot",
        "captured",
        "SNP",
        ["offered", "answered", "abandoned", "avg_wait_seconds"],
    ),
]


@pytest.mark.parametrize("entity,status,prefix,numeric", WEEKDAY)
def test_workforce_weekday_and_code_span_exact(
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
    ("forecast", "draft"),
    ("staffing_plan", "draft"),
    ("adherence_event", "recorded"),
    ("aux_code", "active"),
    ("break_entry", "open"),
    ("service_snapshot", "captured"),
]


@pytest.mark.parametrize("entity,status", NOTES)
def test_workforce_notes_profile_exact(store, seeder, monkeypatch, entity, status):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity, notes="checked the workforce queue twice")
    result = report_result(store, f"{entity}_notes_profile")
    assert result["rows"] == [
        {
            "status": status,
            "records": 1,
            "empty_notes": 0,
            "short_notes": 1,
            "medium_notes": 0,
            "long_notes": 0,
            "note_chars": 33,
            "longest_note": 33,
        }
    ]
    complete = report_result(store, f"{entity}_completeness_profile")
    assert complete["rows"][0]["with_notes"] == 1
    assert complete["rows"][0]["without_notes"] == 0


REF_COVERAGE = [
    ("forecast", {"status": "draft", "records": 1, "linked_queue": 1, "targets_queue": 1}),
    ("staffing_plan", {"status": "draft", "records": 1, "linked_queue": 1, "targets_queue": 1}),
    (
        "adherence_event",
        {
            "status": "recorded",
            "records": 1,
            "linked_agent": 1,
            "targets_agent": 1,
            "linked_shift": 0,
            "targets_shift": 0,
        },
    ),
    (
        "break_entry",
        {
            "status": "open",
            "records": 1,
            "linked_agent": 1,
            "targets_agent": 1,
            "linked_aux_code": 1,
            "targets_aux_code": 1,
        },
    ),
    (
        "service_snapshot",
        {"status": "captured", "records": 1, "linked_queue": 1, "targets_queue": 1},
    ),
]


@pytest.mark.parametrize("entity,expected", REF_COVERAGE)
def test_workforce_ref_coverage_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity)
    result = report_result(store, f"{entity}_ref_coverage_profile")
    assert result["rows"] == [expected]


def test_forecast_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "forecast_completeness_profile")
    assert code == 0 and payload["report"] == "forecast_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "forecast_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "forecast_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "forecast_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "forecast_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_staffing_plan_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "staffing_plan_completeness_profile")
    assert code == 0 and payload["report"] == "staffing_plan_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "staffing_plan_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "staffing_plan_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "staffing_plan_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "staffing_plan_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_adherence_event_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "adherence_event_completeness_profile")
    assert code == 0 and payload["report"] == "adherence_event_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "adherence_event_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "adherence_event_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "adherence_event_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "adherence_event_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_aux_code_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "aux_code_completeness_profile")
    assert code == 0 and payload["report"] == "aux_code_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "aux_code_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "aux_code_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "aux_code_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "aux_code_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_break_entry_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "break_entry_completeness_profile")
    assert code == 0 and payload["report"] == "break_entry_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "break_entry_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "break_entry_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "break_entry_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "break_entry_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_service_snapshot_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "service_snapshot_completeness_profile")
    assert code == 0 and payload["report"] == "service_snapshot_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "service_snapshot_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "service_snapshot_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "service_snapshot_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "service_snapshot_notes_profile")
    assert code == 0 and payload["row_count"] == 0


SCENARIO = [
    "forecast",
    "staffing_plan",
    "adherence_event",
    "aux_code",
    "break_entry",
    "service_snapshot",
]


@pytest.mark.parametrize("entity", SCENARIO)
def test_workforce_profile_scenario_totals(store, seeder, monkeypatch, entity):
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


def test_workforce_profile_param_refusals(store):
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
