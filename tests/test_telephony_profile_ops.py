"""Profile depth tests for the telephony group: exact profile ledgers."""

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

ENTITIES = group_entities("telephony")
PINNED = "2026-01-15T10:00:00+00:00"


def test_telephony_profile_reports_registered(store):
    names = profile_reports("telephony")
    assert len(names) == len(ENTITIES) * 6 - 1
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_telephony_profile_reports_empty_quiet(store):
    for name in profile_reports("telephony"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    (
        "trunk",
        {
            "status": "provisioning",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_site": 0,
            "missing_site": 1,
        },
    ),
    (
        "extension",
        {
            "status": "available",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_agent": 1,
            "missing_agent": 0,
            "filled_queue": 0,
            "missing_queue": 1,
            "filled_site": 0,
            "missing_site": 1,
        },
    ),
    ("ivr_flow", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "ivr_node",
        {
            "status": "active",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_digit": 0,
            "missing_digit": 1,
        },
    ),
    (
        "recording",
        {
            "status": "stored",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_consent": 1,
            "missing_consent": 0,
        },
    ),
    ("retention_policy", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_telephony_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0


FRESHNESS = [
    ("trunk", "provisioning"),
    ("extension", "available"),
    ("ivr_flow", "draft"),
    ("ivr_node", "active"),
    ("recording", "stored"),
    ("retention_policy", "draft"),
]


@pytest.mark.parametrize("entity,status", FRESHNESS)
def test_telephony_freshness_bands_exact(store, seeder, monkeypatch, entity, status):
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
    ("trunk", "provisioning", "TRK", ["channels", "monthly_cost"]),
    ("extension", "available", "EXT", []),
    ("ivr_flow", "draft", "IVR", ["version"]),
    ("ivr_node", "active", "IVN", []),
    ("recording", "stored", "REC", ["duration_seconds"]),
    ("retention_policy", "draft", "RTP", ["retain_days"]),
]


@pytest.mark.parametrize("entity,status,prefix,numeric", WEEKDAY)
def test_telephony_weekday_and_code_span_exact(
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
    ("trunk", "provisioning"),
    ("extension", "available"),
    ("ivr_flow", "draft"),
    ("ivr_node", "active"),
    ("recording", "stored"),
    ("retention_policy", "draft"),
]


@pytest.mark.parametrize("entity,status", NOTES)
def test_telephony_notes_profile_exact(store, seeder, monkeypatch, entity, status):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity, notes="checked the telephony queue twice")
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
    ("trunk", {"status": "provisioning", "records": 1, "linked_site": 0, "targets_site": 0}),
    (
        "extension",
        {
            "status": "available",
            "records": 1,
            "linked_agent": 1,
            "targets_agent": 1,
            "linked_queue": 0,
            "targets_queue": 0,
            "linked_site": 0,
            "targets_site": 0,
        },
    ),
    ("ivr_flow", {"status": "draft", "records": 1, "linked_queue": 1, "targets_queue": 1}),
    ("ivr_node", {"status": "active", "records": 1, "linked_flow": 1, "targets_flow": 1}),
    ("recording", {"status": "stored", "records": 1, "linked_call": 1, "targets_call": 1}),
]


@pytest.mark.parametrize("entity,expected", REF_COVERAGE)
def test_telephony_ref_coverage_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity)
    result = report_result(store, f"{entity}_ref_coverage_profile")
    assert result["rows"] == [expected]


def test_trunk_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "trunk_completeness_profile")
    assert code == 0 and payload["report"] == "trunk_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "trunk_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "trunk_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "trunk_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "trunk_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_extension_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "extension_completeness_profile")
    assert code == 0 and payload["report"] == "extension_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "extension_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "extension_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "extension_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "extension_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_ivr_flow_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "ivr_flow_completeness_profile")
    assert code == 0 and payload["report"] == "ivr_flow_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "ivr_flow_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "ivr_flow_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "ivr_flow_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "ivr_flow_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_ivr_node_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "ivr_node_completeness_profile")
    assert code == 0 and payload["report"] == "ivr_node_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "ivr_node_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "ivr_node_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "ivr_node_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "ivr_node_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_recording_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "recording_completeness_profile")
    assert code == 0 and payload["report"] == "recording_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "recording_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "recording_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "recording_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "recording_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_retention_policy_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "retention_policy_completeness_profile")
    assert code == 0 and payload["report"] == "retention_policy_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "retention_policy_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "retention_policy_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "retention_policy_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "retention_policy_notes_profile")
    assert code == 0 and payload["row_count"] == 0


SCENARIO = [
    "trunk",
    "extension",
    "ivr_flow",
    "ivr_node",
    "recording",
    "retention_policy",
]


@pytest.mark.parametrize("entity", SCENARIO)
def test_telephony_profile_scenario_totals(store, seeder, monkeypatch, entity):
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


def test_telephony_profile_param_refusals(store):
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
