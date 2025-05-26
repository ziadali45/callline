"""Profile depth tests for the people group: exact profile ledgers."""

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

ENTITIES = group_entities("people")
PINNED = "2026-01-15T10:00:00+00:00"


def test_people_profile_reports_registered(store):
    names = profile_reports("people")
    assert len(names) == len(ENTITIES) * 6 - 1
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_people_profile_reports_empty_quiet(store):
    for name in profile_reports("people"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    (
        "agent",
        {
            "status": "applicant",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_site": 0,
            "missing_site": 1,
        },
    ),
    (
        "team",
        {
            "status": "forming",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_queue": 0,
            "missing_queue": 1,
            "filled_location": 0,
            "missing_location": 1,
        },
    ),
    ("team_member", {"status": "active", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "agent_skill",
        {
            "status": "active",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_certified_on": 0,
            "missing_certified_on": 1,
            "filled_expires_on": 0,
            "missing_expires_on": 1,
        },
    ),
    ("shift_pattern", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "roster_entry",
        {
            "status": "planned",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_queue": 0,
            "missing_queue": 1,
        },
    ),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_people_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0


FRESHNESS = [
    ("agent", "applicant"),
    ("team", "forming"),
    ("team_member", "active"),
    ("agent_skill", "active"),
    ("shift_pattern", "draft"),
    ("roster_entry", "planned"),
]


@pytest.mark.parametrize("entity,status", FRESHNESS)
def test_people_freshness_bands_exact(store, seeder, monkeypatch, entity, status):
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
    ("agent", "applicant", "AGT", []),
    ("team", "forming", "TEA", ["max_size"]),
    ("team_member", "active", "TMB", []),
    ("agent_skill", "active", "ASK", ["level"]),
    ("shift_pattern", "draft", "SHP", ["break_minutes"]),
    ("roster_entry", "planned", "ROS", []),
]


@pytest.mark.parametrize("entity,status,prefix,numeric", WEEKDAY)
def test_people_weekday_and_code_span_exact(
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
    ("agent", "applicant"),
    ("team", "forming"),
    ("team_member", "active"),
    ("agent_skill", "active"),
    ("shift_pattern", "draft"),
    ("roster_entry", "planned"),
]


@pytest.mark.parametrize("entity,status", NOTES)
def test_people_notes_profile_exact(store, seeder, monkeypatch, entity, status):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity, notes="checked the people queue twice")
    result = report_result(store, f"{entity}_notes_profile")
    assert result["rows"] == [
        {
            "status": status,
            "records": 1,
            "empty_notes": 0,
            "short_notes": 1,
            "medium_notes": 0,
            "long_notes": 0,
            "note_chars": 30,
            "longest_note": 30,
        }
    ]
    complete = report_result(store, f"{entity}_completeness_profile")
    assert complete["rows"][0]["with_notes"] == 1
    assert complete["rows"][0]["without_notes"] == 0


REF_COVERAGE = [
    ("agent", {"status": "applicant", "records": 1, "linked_site": 0, "targets_site": 0}),
    ("team", {"status": "forming", "records": 1, "linked_queue": 0, "targets_queue": 0}),
    (
        "team_member",
        {
            "status": "active",
            "records": 1,
            "linked_team": 1,
            "targets_team": 1,
            "linked_agent": 1,
            "targets_agent": 1,
        },
    ),
    (
        "agent_skill",
        {
            "status": "active",
            "records": 1,
            "linked_agent": 1,
            "targets_agent": 1,
            "linked_skill": 1,
            "targets_skill": 1,
        },
    ),
    (
        "roster_entry",
        {
            "status": "planned",
            "records": 1,
            "linked_agent": 1,
            "targets_agent": 1,
            "linked_pattern": 1,
            "targets_pattern": 1,
            "linked_queue": 0,
            "targets_queue": 0,
        },
    ),
]


@pytest.mark.parametrize("entity,expected", REF_COVERAGE)
def test_people_ref_coverage_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity)
    result = report_result(store, f"{entity}_ref_coverage_profile")
    assert result["rows"] == [expected]


def test_agent_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "agent_completeness_profile")
    assert code == 0 and payload["report"] == "agent_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "agent_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "agent_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "agent_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "agent_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_team_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "team_completeness_profile")
    assert code == 0 and payload["report"] == "team_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "team_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "team_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "team_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "team_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_team_member_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "team_member_completeness_profile")
    assert code == 0 and payload["report"] == "team_member_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "team_member_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "team_member_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "team_member_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "team_member_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_agent_skill_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "agent_skill_completeness_profile")
    assert code == 0 and payload["report"] == "agent_skill_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "agent_skill_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "agent_skill_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "agent_skill_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "agent_skill_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_shift_pattern_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "shift_pattern_completeness_profile")
    assert code == 0 and payload["report"] == "shift_pattern_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "shift_pattern_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "shift_pattern_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "shift_pattern_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "shift_pattern_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_roster_entry_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "roster_entry_completeness_profile")
    assert code == 0 and payload["report"] == "roster_entry_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "roster_entry_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "roster_entry_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "roster_entry_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "roster_entry_notes_profile")
    assert code == 0 and payload["row_count"] == 0


SCENARIO = [
    "agent",
    "team",
    "team_member",
    "agent_skill",
    "shift_pattern",
    "roster_entry",
]


@pytest.mark.parametrize("entity", SCENARIO)
def test_people_profile_scenario_totals(store, seeder, monkeypatch, entity):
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


def test_people_profile_param_refusals(store):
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
