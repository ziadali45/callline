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


FRESHNESS = [
    ("shift", "scheduled"),
    ("shift_swap", "requested"),
    ("absence", "reported"),
    ("leave_request", "requested"),
    ("overtime_request", "requested"),
    ("holiday", "declared"),
]


@pytest.mark.parametrize("entity,status", FRESHNESS)
def test_scheduling_freshness_bands_exact(store, seeder, monkeypatch, entity, status):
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
    ("shift", "scheduled", "SHF", ["planned_break_minutes"]),
    ("shift_swap", "requested", "SWP", []),
    ("absence", "reported", "ABS", []),
    ("leave_request", "requested", "LEV", ["days"]),
    ("overtime_request", "requested", "OVT", ["hours", "rate_multiplier_pct"]),
    ("holiday", "declared", "HOL", []),
]


@pytest.mark.parametrize("entity,status,prefix,numeric", WEEKDAY)
def test_scheduling_weekday_and_code_span_exact(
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
        assert row[f"total_{name}"] == record[name]
        assert row[f"max_{name}"] == record[name]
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
    ("shift", "scheduled"),
    ("shift_swap", "requested"),
    ("absence", "reported"),
    ("leave_request", "requested"),
    ("overtime_request", "requested"),
    ("holiday", "declared"),
]


@pytest.mark.parametrize("entity,status", NOTES)
def test_scheduling_notes_profile_exact(store, seeder, monkeypatch, entity, status):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity, notes="checked the scheduling queue twice")
    result = report_result(store, f"{entity}_notes_profile")
    assert result["rows"] == [
        {
            "status": status,
            "records": 1,
            "empty_notes": 0,
            "short_notes": 1,
            "medium_notes": 0,
            "long_notes": 0,
            "note_chars": 34,
            "longest_note": 34,
        }
    ]
    complete = report_result(store, f"{entity}_completeness_profile")
    assert complete["rows"][0]["with_notes"] == 1
    assert complete["rows"][0]["without_notes"] == 0


REF_COVERAGE = [
    (
        "shift",
        {
            "status": "scheduled",
            "records": 1,
            "linked_agent": 1,
            "targets_agent": 1,
            "linked_queue": 1,
            "targets_queue": 1,
        },
    ),
    (
        "shift_swap",
        {
            "status": "requested",
            "records": 1,
            "linked_shift": 1,
            "targets_shift": 1,
            "linked_requester": 1,
            "targets_requester": 1,
            "linked_cover": 1,
            "targets_cover": 1,
        },
    ),
    ("absence", {"status": "reported", "records": 1, "linked_agent": 1, "targets_agent": 1}),
    ("leave_request", {"status": "requested", "records": 1, "linked_agent": 1, "targets_agent": 1}),
    (
        "overtime_request",
        {"status": "requested", "records": 1, "linked_agent": 1, "targets_agent": 1},
    ),
    ("holiday", {"status": "declared", "records": 1, "linked_site": 0, "targets_site": 0}),
]


@pytest.mark.parametrize("entity,expected", REF_COVERAGE)
def test_scheduling_ref_coverage_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity)
    result = report_result(store, f"{entity}_ref_coverage_profile")
    assert result["rows"] == [expected]


def test_shift_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "shift_completeness_profile")
    assert code == 0 and payload["report"] == "shift_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "shift_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "shift_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "shift_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "shift_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_shift_swap_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "shift_swap_completeness_profile")
    assert code == 0 and payload["report"] == "shift_swap_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "shift_swap_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "shift_swap_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "shift_swap_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "shift_swap_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_absence_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "absence_completeness_profile")
    assert code == 0 and payload["report"] == "absence_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "absence_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "absence_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "absence_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "absence_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_leave_request_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "leave_request_completeness_profile")
    assert code == 0 and payload["report"] == "leave_request_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "leave_request_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "leave_request_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "leave_request_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "leave_request_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_overtime_request_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "overtime_request_completeness_profile")
    assert code == 0 and payload["report"] == "overtime_request_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "overtime_request_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "overtime_request_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "overtime_request_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "overtime_request_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_holiday_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "holiday_completeness_profile")
    assert code == 0 and payload["report"] == "holiday_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "holiday_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "holiday_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "holiday_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "holiday_notes_profile")
    assert code == 0 and payload["row_count"] == 0


SCENARIO = [
    "shift",
    "shift_swap",
    "absence",
    "leave_request",
    "overtime_request",
    "holiday",
]


@pytest.mark.parametrize("entity", SCENARIO)
def test_scheduling_profile_scenario_totals(store, seeder, monkeypatch, entity):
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


def test_scheduling_profile_param_refusals(store):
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
