"""Second profile depth tests for the people group."""

from __future__ import annotations

import pytest

from harness import (
    group_entities,
    pin_clock,
    profile2_reports,
    refused,
    report_result,
    run_json,
)

ENTITIES = group_entities("people")
PINNED = "2026-01-15T10:00:00+00:00"


def test_people_profile2_reports_registered(store):
    names = profile2_reports("people")
    assert len(names) == len(ENTITIES) * 6 - 5
    for entity in ENTITIES:
        assert f"{entity}_lifecycle_profile2" in names
        assert f"{entity}_text_span_profile2" in names
        assert f"{entity}_flag_mix_profile2" in names
        assert f"{entity}_status_age_profile2" in names


def test_people_profile2_reports_empty_quiet(store):
    for name in profile2_reports("people"):
        params = {"as_of": "2026-01-15"} if ("date_span" in name or "status_age" in name) else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name


LIFECYCLE = [
    ("agent", "applicant"),
    ("team", "forming"),
    ("team_member", "active"),
    ("agent_skill", "active"),
    ("shift_pattern", "draft"),
    ("roster_entry", "planned"),
]


@pytest.mark.parametrize("entity,status", LIFECYCLE)
def test_people_lifecycle_exact(store, seeder, monkeypatch, entity, status):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity, notes="lifecycle check")
    result = report_result(store, f"{entity}_lifecycle_profile2")
    assert result["rows"] == [
        {
            "status": status,
            "records": 1,
            "share_bp": 10000,
            "dwell_hours_total": 0,
            "dwell_hours_max": 0,
            "note_chars": 15,
            "codes": 1,
        }
    ]
    assert record["code"].endswith("-0001")


TEXT_FLAG = [
    ("agent", "applicant", "name", []),
    ("team", "forming", "name", []),
    ("team_member", "active", "team", []),
    ("agent_skill", "active", "agent", []),
    ("shift_pattern", "draft", "name", []),
    ("roster_entry", "planned", "agent", []),
]


@pytest.mark.parametrize("entity,status,label,flags", TEXT_FLAG)
def test_people_text_span_and_flag_mix_exact(
    store, seeder, monkeypatch, entity, status, label, flags
):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    text = report_result(store, f"{entity}_text_span_profile2")
    length = len(str(record[label]))
    assert text["rows"] == [
        {
            "status": status,
            "records": 1,
            "distinct_labels": 1,
            "shortest_label": length,
            "longest_label": length,
            "avg_label_x10": length * 10,
            "short_labels": 1 if length <= 8 else 0,
            "long_labels": 1 if length > 24 else 0,
        }
    ]
    mix = report_result(store, f"{entity}_flag_mix_profile2")
    expected = {"status": status, "records": 1}
    for flag in flags:
        expected[f"{flag}_on"] = 1 if record[flag] else 0
        expected[f"{flag}_off"] = 0 if record[flag] else 1
    assert mix["rows"] == [expected]


DATE_NUMERIC = [
    ("agent", "applicant", "hired_on", None),
    ("team", "forming", None, "max_size"),
    ("team_member", "active", "joined_on", None),
    ("agent_skill", "active", "certified_on", "level"),
    ("shift_pattern", "draft", None, "break_minutes"),
    ("roster_entry", "planned", "work_date", None),
]


@pytest.mark.parametrize("entity,status,dated,numeric", DATE_NUMERIC)
def test_people_date_span_numeric_bands_status_age_exact(
    store, seeder, monkeypatch, entity, status, dated, numeric
):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    if dated is not None:
        span = report_result(store, f"{entity}_date_span_profile2", as_of="2026-01-15")
        day = str(record[dated])[:10] if record[dated] else None
        assert span["rows"] == [
            {
                "status": status,
                "records": 1,
                "earliest": day,
                "latest": day,
                "distinct_days": 1 if day else 0,
                "before_as_of": 1 if day and day < "2026-01-15" else 0,
                "from_as_of": 1 if day and day >= "2026-01-15" else 0,
            }
        ]
    if numeric is not None:
        bands = report_result(store, f"{entity}_numeric_bands_profile2")
        value = record[numeric] or 0
        assert bands["rows"] == [
            {
                "status": status,
                "records": 1,
                "zero_band": 1 if value == 0 else 0,
                "small_band": 1 if 1 <= value <= 99 else 0,
                "medium_band": 1 if 100 <= value <= 999 else 0,
                "large_band": 1 if value >= 1000 else 0,
                f"total_{numeric}": value,
                f"max_{numeric}": value,
            }
        ]
    age = report_result(store, f"{entity}_status_age_profile2", as_of="2026-01-25")
    assert age["rows"] == [
        {
            "status": status,
            "records": 1,
            "avg_age_days_x10": 90,
            "oldest_age_days": 9,
            "newest_age_days": 9,
            "first_created": PINNED,
            "last_created": PINNED,
        }
    ]


def test_agent_profile2_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "agent_lifecycle_profile2")
    assert code == 0 and payload["report"] == "agent_lifecycle_profile2"
    assert payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "agent_text_span_profile2")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "agent_flag_mix_profile2")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "agent_status_age_profile2", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0


def test_team_profile2_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "team_lifecycle_profile2")
    assert code == 0 and payload["report"] == "team_lifecycle_profile2"
    assert payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "team_text_span_profile2")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "team_flag_mix_profile2")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "team_status_age_profile2", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0


def test_team_member_profile2_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "team_member_lifecycle_profile2")
    assert code == 0 and payload["report"] == "team_member_lifecycle_profile2"
    assert payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "team_member_text_span_profile2")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "team_member_flag_mix_profile2")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "team_member_status_age_profile2", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0


def test_agent_skill_profile2_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "agent_skill_lifecycle_profile2")
    assert code == 0 and payload["report"] == "agent_skill_lifecycle_profile2"
    assert payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "agent_skill_text_span_profile2")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "agent_skill_flag_mix_profile2")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "agent_skill_status_age_profile2", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0


def test_shift_pattern_profile2_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "shift_pattern_lifecycle_profile2")
    assert code == 0 and payload["report"] == "shift_pattern_lifecycle_profile2"
    assert payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "shift_pattern_text_span_profile2")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "shift_pattern_flag_mix_profile2")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "shift_pattern_status_age_profile2", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0


def test_roster_entry_profile2_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "roster_entry_lifecycle_profile2")
    assert code == 0 and payload["report"] == "roster_entry_lifecycle_profile2"
    assert payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "roster_entry_text_span_profile2")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "roster_entry_flag_mix_profile2")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "roster_entry_status_age_profile2", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0


SCENARIO = [
    "agent",
    "team",
    "team_member",
    "agent_skill",
    "shift_pattern",
    "roster_entry",
]


@pytest.mark.parametrize("entity", SCENARIO)
def test_people_profile2_scenario_totals(store, seeder, monkeypatch, entity):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity)
    seeder.seed(entity)
    lifecycle = report_result(store, f"{entity}_lifecycle_profile2")
    assert sum(row["records"] for row in lifecycle["rows"]) == 2
    assert sum(row["share_bp"] for row in lifecycle["rows"]) == 10000
    assert sum(row["codes"] for row in lifecycle["rows"]) == 2
    age = report_result(store, f"{entity}_status_age_profile2", as_of="2026-02-14")
    assert sum(row["records"] for row in age["rows"]) == 2
    assert all(row["oldest_age_days"] == 29 for row in age["rows"])


def test_people_profile2_param_refusals(store):
    refused(
        "bad_date",
        report_result,
        store,
        ENTITIES[0] + "_status_age_profile2",
        as_of="not-a-date",
    )
    refused(
        "missing_param",
        report_result,
        store,
        ENTITIES[0] + "_status_age_profile2",
    )
