"""Profile depth tests for the compliance group: exact profile ledgers."""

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

ENTITIES = group_entities("compliance")
PINNED = "2026-01-15T10:00:00+00:00"


def test_compliance_profile_reports_registered(store):
    names = profile_reports("compliance")
    assert len(names) == len(ENTITIES) * 6 - 4
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_compliance_profile_reports_empty_quiet(store):
    for name in profile_reports("compliance"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    (
        "compliance_check",
        {
            "status": "scheduled",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_evidence_ref": 0,
            "missing_evidence_ref": 1,
        },
    ),
    ("audit_finding", {"status": "open", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("data_request", {"status": "received", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "breach_incident",
        {
            "status": "reported",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_notified": 1,
            "missing_notified": 0,
        },
    ),
    (
        "consent_record",
        {
            "status": "active",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_granted": 1,
            "missing_granted": 0,
        },
    ),
    (
        "complaint",
        {
            "status": "received",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_client": 0,
            "missing_client": 1,
        },
    ),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_compliance_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0


FRESHNESS = [
    ("compliance_check", "scheduled"),
    ("audit_finding", "open"),
    ("data_request", "received"),
    ("breach_incident", "reported"),
    ("consent_record", "active"),
    ("complaint", "received"),
]


@pytest.mark.parametrize("entity,status", FRESHNESS)
def test_compliance_freshness_bands_exact(store, seeder, monkeypatch, entity, status):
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
    ("compliance_check", "scheduled", "CCK", []),
    ("audit_finding", "open", "AUF", []),
    ("data_request", "received", "DAR", []),
    ("breach_incident", "reported", "BRI", ["records_affected"]),
    ("consent_record", "active", "CNS", []),
    ("complaint", "received", "CPL", []),
]


@pytest.mark.parametrize("entity,status,prefix,numeric", WEEKDAY)
def test_compliance_weekday_and_code_span_exact(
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
    ("compliance_check", "scheduled"),
    ("audit_finding", "open"),
    ("data_request", "received"),
    ("breach_incident", "reported"),
    ("consent_record", "active"),
    ("complaint", "received"),
]


@pytest.mark.parametrize("entity,status", NOTES)
def test_compliance_notes_profile_exact(store, seeder, monkeypatch, entity, status):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity, notes="checked the compliance queue twice")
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
        "audit_finding",
        {
            "status": "open",
            "records": 1,
            "linked_compliance_check": 1,
            "targets_compliance_check": 1,
        },
    ),
    ("complaint", {"status": "received", "records": 1, "linked_client": 0, "targets_client": 0}),
]


@pytest.mark.parametrize("entity,expected", REF_COVERAGE)
def test_compliance_ref_coverage_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity)
    result = report_result(store, f"{entity}_ref_coverage_profile")
    assert result["rows"] == [expected]


def test_compliance_check_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "compliance_check_completeness_profile")
    assert code == 0 and payload["report"] == "compliance_check_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "compliance_check_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "compliance_check_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "compliance_check_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "compliance_check_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_audit_finding_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "audit_finding_completeness_profile")
    assert code == 0 and payload["report"] == "audit_finding_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "audit_finding_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "audit_finding_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "audit_finding_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "audit_finding_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_data_request_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "data_request_completeness_profile")
    assert code == 0 and payload["report"] == "data_request_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "data_request_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "data_request_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "data_request_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "data_request_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_breach_incident_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "breach_incident_completeness_profile")
    assert code == 0 and payload["report"] == "breach_incident_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "breach_incident_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "breach_incident_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "breach_incident_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "breach_incident_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_consent_record_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "consent_record_completeness_profile")
    assert code == 0 and payload["report"] == "consent_record_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "consent_record_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "consent_record_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "consent_record_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "consent_record_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_complaint_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "complaint_completeness_profile")
    assert code == 0 and payload["report"] == "complaint_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "complaint_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "complaint_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "complaint_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "complaint_notes_profile")
    assert code == 0 and payload["row_count"] == 0


SCENARIO = [
    "compliance_check",
    "audit_finding",
    "data_request",
    "breach_incident",
    "consent_record",
    "complaint",
]


@pytest.mark.parametrize("entity", SCENARIO)
def test_compliance_profile_scenario_totals(store, seeder, monkeypatch, entity):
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


def test_compliance_profile_param_refusals(store):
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
