"""Profile depth tests for the quality group: exact profile ledgers."""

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

ENTITIES = group_entities("quality")
PINNED = "2026-01-15T10:00:00+00:00"


def test_quality_profile_reports_registered(store):
    names = profile_reports("quality")
    assert len(names) == len(ENTITIES) * 6 - 1
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_quality_profile_reports_empty_quiet(store):
    for name in profile_reports("quality"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    (
        "qa_criterion",
        {
            "status": "draft",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_critical": 1,
            "missing_critical": 0,
            "filled_description": 0,
            "missing_description": 1,
        },
    ),
    (
        "qa_evaluation",
        {
            "status": "draft",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_call": 0,
            "missing_call": 1,
            "filled_notes_summary": 0,
            "missing_notes_summary": 1,
        },
    ),
    (
        "coaching_session",
        {
            "status": "scheduled",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_completed_at": 0,
            "missing_completed_at": 1,
            "filled_outcome": 0,
            "missing_outcome": 1,
        },
    ),
    (
        "training_course",
        {
            "status": "draft",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_skill": 0,
            "missing_skill": 1,
        },
    ),
    (
        "training_enrollment",
        {
            "status": "enrolled",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_score": 0,
            "missing_score": 1,
        },
    ),
    ("performance_review", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_quality_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0


FRESHNESS = [
    ("qa_criterion", "draft"),
    ("qa_evaluation", "draft"),
    ("coaching_session", "scheduled"),
    ("training_course", "draft"),
    ("training_enrollment", "enrolled"),
    ("performance_review", "draft"),
]


@pytest.mark.parametrize("entity,status", FRESHNESS)
def test_quality_freshness_bands_exact(store, seeder, monkeypatch, entity, status):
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
    ("qa_criterion", "draft", "QAC", ["weight"]),
    ("qa_evaluation", "draft", "QAE", ["score"]),
    ("coaching_session", "scheduled", "COA", []),
    ("training_course", "draft", "TRC", ["duration_hours", "capacity"]),
    ("training_enrollment", "enrolled", "TRE", ["score"]),
    ("performance_review", "draft", "PRV", ["rating"]),
]


@pytest.mark.parametrize("entity,status,prefix,numeric", WEEKDAY)
def test_quality_weekday_and_code_span_exact(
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
    ("qa_criterion", "draft"),
    ("qa_evaluation", "draft"),
    ("coaching_session", "scheduled"),
    ("training_course", "draft"),
    ("training_enrollment", "enrolled"),
    ("performance_review", "draft"),
]


@pytest.mark.parametrize("entity,status", NOTES)
def test_quality_notes_profile_exact(store, seeder, monkeypatch, entity, status):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity, notes="checked the quality queue twice")
    result = report_result(store, f"{entity}_notes_profile")
    assert result["rows"] == [
        {
            "status": status,
            "records": 1,
            "empty_notes": 0,
            "short_notes": 1,
            "medium_notes": 0,
            "long_notes": 0,
            "note_chars": 31,
            "longest_note": 31,
        }
    ]
    complete = report_result(store, f"{entity}_completeness_profile")
    assert complete["rows"][0]["with_notes"] == 1
    assert complete["rows"][0]["without_notes"] == 0


REF_COVERAGE = [
    (
        "qa_evaluation",
        {
            "status": "draft",
            "records": 1,
            "linked_agent": 1,
            "targets_agent": 1,
            "linked_evaluator": 1,
            "targets_evaluator": 1,
            "linked_call": 0,
            "targets_call": 0,
        },
    ),
    (
        "coaching_session",
        {
            "status": "scheduled",
            "records": 1,
            "linked_agent": 1,
            "targets_agent": 1,
            "linked_coach": 1,
            "targets_coach": 1,
        },
    ),
    ("training_course", {"status": "draft", "records": 1, "linked_skill": 0, "targets_skill": 0}),
    (
        "training_enrollment",
        {
            "status": "enrolled",
            "records": 1,
            "linked_course": 1,
            "targets_course": 1,
            "linked_agent": 1,
            "targets_agent": 1,
        },
    ),
    (
        "performance_review",
        {
            "status": "draft",
            "records": 1,
            "linked_agent": 1,
            "targets_agent": 1,
            "linked_reviewer": 1,
            "targets_reviewer": 1,
        },
    ),
]


@pytest.mark.parametrize("entity,expected", REF_COVERAGE)
def test_quality_ref_coverage_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity)
    result = report_result(store, f"{entity}_ref_coverage_profile")
    assert result["rows"] == [expected]


def test_qa_criterion_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "qa_criterion_completeness_profile")
    assert code == 0 and payload["report"] == "qa_criterion_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "qa_criterion_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "qa_criterion_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "qa_criterion_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "qa_criterion_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_qa_evaluation_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "qa_evaluation_completeness_profile")
    assert code == 0 and payload["report"] == "qa_evaluation_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "qa_evaluation_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "qa_evaluation_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "qa_evaluation_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "qa_evaluation_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_coaching_session_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "coaching_session_completeness_profile")
    assert code == 0 and payload["report"] == "coaching_session_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "coaching_session_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "coaching_session_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "coaching_session_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "coaching_session_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_training_course_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "training_course_completeness_profile")
    assert code == 0 and payload["report"] == "training_course_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "training_course_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "training_course_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "training_course_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "training_course_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_training_enrollment_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(
        db_path, capsys, "report", "training_enrollment_completeness_profile"
    )
    assert code == 0 and payload["report"] == "training_enrollment_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "training_enrollment_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "training_enrollment_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "training_enrollment_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "training_enrollment_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_performance_review_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(
        db_path, capsys, "report", "performance_review_completeness_profile"
    )
    assert code == 0 and payload["report"] == "performance_review_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "performance_review_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "performance_review_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "performance_review_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "performance_review_notes_profile")
    assert code == 0 and payload["row_count"] == 0


SCENARIO = [
    "qa_criterion",
    "qa_evaluation",
    "coaching_session",
    "training_course",
    "training_enrollment",
    "performance_review",
]


@pytest.mark.parametrize("entity", SCENARIO)
def test_quality_profile_scenario_totals(store, seeder, monkeypatch, entity):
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


def test_quality_profile_param_refusals(store):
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
