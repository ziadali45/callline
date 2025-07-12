"""Profile depth tests for the campaigns group: exact profile ledgers."""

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

ENTITIES = group_entities("campaigns")
PINNED = "2026-01-15T10:00:00+00:00"


def test_campaigns_profile_reports_registered(store):
    names = profile_reports("campaigns")
    assert len(names) == len(ENTITIES) * 6 - 1
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_campaigns_profile_reports_empty_quiet(store):
    for name in profile_reports("campaigns"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    ("campaign", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("campaign_list", {"status": "loading", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "lead",
        {
            "status": "new",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_last_attempt_at": 0,
            "missing_last_attempt_at": 1,
        },
    ),
    ("lead_attempt", {"status": "recorded", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "script",
        {
            "status": "draft",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_queue": 0,
            "missing_queue": 1,
            "filled_approved_by": 0,
            "missing_approved_by": 1,
        },
    ),
    ("knowledge_article", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_campaigns_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0


FRESHNESS = [
    ("campaign", "draft"),
    ("campaign_list", "loading"),
    ("lead", "new"),
    ("lead_attempt", "recorded"),
    ("script", "draft"),
    ("knowledge_article", "draft"),
]


@pytest.mark.parametrize("entity,status", FRESHNESS)
def test_campaigns_freshness_bands_exact(store, seeder, monkeypatch, entity, status):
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
    ("campaign", "draft", "CMP", ["budget", "target_conversions"]),
    ("campaign_list", "loading", "CML", ["record_count"]),
    ("lead", "new", "LED", ["priority", "attempts"]),
    ("lead_attempt", "recorded", "LAT", []),
    ("script", "draft", "SCR", ["version"]),
    ("knowledge_article", "draft", "KBA", []),
]


@pytest.mark.parametrize("entity,status,prefix,numeric", WEEKDAY)
def test_campaigns_weekday_and_code_span_exact(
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
    ("campaign", "draft"),
    ("campaign_list", "loading"),
    ("lead", "new"),
    ("lead_attempt", "recorded"),
    ("script", "draft"),
    ("knowledge_article", "draft"),
]


@pytest.mark.parametrize("entity,status", NOTES)
def test_campaigns_notes_profile_exact(store, seeder, monkeypatch, entity, status):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity, notes="checked the campaigns queue twice")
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
    ("campaign", {"status": "draft", "records": 1, "linked_client": 1, "targets_client": 1}),
    (
        "campaign_list",
        {"status": "loading", "records": 1, "linked_campaign": 1, "targets_campaign": 1},
    ),
    ("lead", {"status": "new", "records": 1, "linked_list": 1, "targets_list": 1}),
    (
        "lead_attempt",
        {
            "status": "recorded",
            "records": 1,
            "linked_lead": 1,
            "targets_lead": 1,
            "linked_agent": 1,
            "targets_agent": 1,
        },
    ),
    ("script", {"status": "draft", "records": 1, "linked_queue": 0, "targets_queue": 0}),
]


@pytest.mark.parametrize("entity,expected", REF_COVERAGE)
def test_campaigns_ref_coverage_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity)
    result = report_result(store, f"{entity}_ref_coverage_profile")
    assert result["rows"] == [expected]


def test_campaign_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "campaign_completeness_profile")
    assert code == 0 and payload["report"] == "campaign_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "campaign_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "campaign_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "campaign_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "campaign_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_campaign_list_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "campaign_list_completeness_profile")
    assert code == 0 and payload["report"] == "campaign_list_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "campaign_list_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "campaign_list_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "campaign_list_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "campaign_list_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_lead_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "lead_completeness_profile")
    assert code == 0 and payload["report"] == "lead_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "lead_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "lead_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "lead_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "lead_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_lead_attempt_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "lead_attempt_completeness_profile")
    assert code == 0 and payload["report"] == "lead_attempt_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "lead_attempt_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "lead_attempt_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "lead_attempt_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "lead_attempt_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_script_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "script_completeness_profile")
    assert code == 0 and payload["report"] == "script_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "script_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "script_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "script_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "script_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_knowledge_article_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "knowledge_article_completeness_profile")
    assert code == 0 and payload["report"] == "knowledge_article_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "knowledge_article_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "knowledge_article_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "knowledge_article_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "knowledge_article_notes_profile")
    assert code == 0 and payload["row_count"] == 0


SCENARIO = [
    "campaign",
    "campaign_list",
    "lead",
    "lead_attempt",
    "script",
    "knowledge_article",
]


@pytest.mark.parametrize("entity", SCENARIO)
def test_campaigns_profile_scenario_totals(store, seeder, monkeypatch, entity):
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


def test_campaigns_profile_param_refusals(store):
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
