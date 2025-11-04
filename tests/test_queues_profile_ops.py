"""Profile depth tests for the queues group: exact profile ledgers."""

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

ENTITIES = group_entities("queues")
PINNED = "2026-01-15T10:00:00+00:00"


def test_queues_profile_reports_registered(store):
    names = profile_reports("queues")
    assert len(names) == len(ENTITIES) * 6 - 3
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_queues_profile_reports_empty_quiet(store):
    for name in profile_reports("queues"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    (
        "queue",
        {
            "status": "planned",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_overflow_queue": 0,
            "missing_overflow_queue": 1,
        },
    ),
    (
        "skill",
        {
            "status": "draft",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_description": 0,
            "missing_description": 1,
            "filled_certification_required": 1,
            "missing_certification_required": 0,
        },
    ),
    ("queue_skill", {"status": "active", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("sla_policy", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "disposition",
        {
            "status": "active",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_requires_callback": 1,
            "missing_requires_callback": 0,
            "filled_counts_as_sale": 1,
            "missing_counts_as_sale": 0,
        },
    ),
    ("wrapup_code", {"status": "active", "records": 1, "with_notes": 0, "without_notes": 1}),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_queues_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0


FRESHNESS = [
    ("queue", "planned"),
    ("skill", "draft"),
    ("queue_skill", "active"),
    ("sla_policy", "draft"),
    ("disposition", "active"),
    ("wrapup_code", "active"),
]


@pytest.mark.parametrize("entity,status", FRESHNESS)
def test_queues_freshness_bands_exact(store, seeder, monkeypatch, entity, status):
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
    ("queue", "planned", "QUE", ["priority", "target_answer_seconds"]),
    ("skill", "draft", "SKL", []),
    ("queue_skill", "active", "QSK", ["minimum_level", "weight"]),
    (
        "sla_policy",
        "draft",
        "SLA",
        ["answer_within_seconds", "answer_pct", "resolution_hours", "penalty_per_point"],
    ),
    ("disposition", "active", "DSP", []),
    ("wrapup_code", "active", "WRP", ["max_seconds"]),
]


@pytest.mark.parametrize("entity,status,prefix,numeric", WEEKDAY)
def test_queues_weekday_and_code_span_exact(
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
    ("queue", "planned"),
    ("skill", "draft"),
    ("queue_skill", "active"),
    ("sla_policy", "draft"),
    ("disposition", "active"),
    ("wrapup_code", "active"),
]


@pytest.mark.parametrize("entity,status", NOTES)
def test_queues_notes_profile_exact(store, seeder, monkeypatch, entity, status):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity, notes="checked the queues queue twice")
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
    (
        "queue",
        {
            "status": "planned",
            "records": 1,
            "linked_client": 1,
            "targets_client": 1,
            "linked_overflow_queue": 0,
            "targets_overflow_queue": 0,
        },
    ),
    (
        "queue_skill",
        {
            "status": "active",
            "records": 1,
            "linked_queue": 1,
            "targets_queue": 1,
            "linked_skill": 1,
            "targets_skill": 1,
        },
    ),
    ("sla_policy", {"status": "draft", "records": 1, "linked_queue": 1, "targets_queue": 1}),
]


@pytest.mark.parametrize("entity,expected", REF_COVERAGE)
def test_queues_ref_coverage_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity)
    result = report_result(store, f"{entity}_ref_coverage_profile")
    assert result["rows"] == [expected]


def test_queue_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "queue_completeness_profile")
    assert code == 0 and payload["report"] == "queue_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "queue_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "queue_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "queue_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "queue_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_skill_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "skill_completeness_profile")
    assert code == 0 and payload["report"] == "skill_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "skill_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "skill_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "skill_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "skill_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_queue_skill_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "queue_skill_completeness_profile")
    assert code == 0 and payload["report"] == "queue_skill_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "queue_skill_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "queue_skill_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "queue_skill_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "queue_skill_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_sla_policy_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "sla_policy_completeness_profile")
    assert code == 0 and payload["report"] == "sla_policy_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "sla_policy_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "sla_policy_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "sla_policy_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "sla_policy_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_disposition_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "disposition_completeness_profile")
    assert code == 0 and payload["report"] == "disposition_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "disposition_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "disposition_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "disposition_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "disposition_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_wrapup_code_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "wrapup_code_completeness_profile")
    assert code == 0 and payload["report"] == "wrapup_code_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "wrapup_code_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "wrapup_code_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "wrapup_code_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "wrapup_code_notes_profile")
    assert code == 0 and payload["row_count"] == 0


SCENARIO = [
    "queue",
    "skill",
    "queue_skill",
    "sla_policy",
    "disposition",
    "wrapup_code",
]


@pytest.mark.parametrize("entity", SCENARIO)
def test_queues_profile_scenario_totals(store, seeder, monkeypatch, entity):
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


def test_queues_profile_param_refusals(store):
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
