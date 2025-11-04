"""Profile depth tests for the facilities group: exact profile ledgers."""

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

ENTITIES = group_entities("facilities")
PINNED = "2026-01-15T10:00:00+00:00"


def test_facilities_profile_reports_registered(store):
    names = profile_reports("facilities")
    assert len(names) == len(ENTITIES) * 6 - 2
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_facilities_profile_reports_empty_quiet(store):
    for name in profile_reports("facilities"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    ("site", {"status": "planned", "records": 1, "with_notes": 0, "without_notes": 1}),
    (
        "workstation",
        {
            "status": "available",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_agent": 0,
            "missing_agent": 1,
            "filled_floor": 0,
            "missing_floor": 1,
        },
    ),
    (
        "headset_asset",
        {
            "status": "in_stock",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_agent": 0,
            "missing_agent": 1,
        },
    ),
    (
        "software_license",
        {
            "status": "active",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_vendor": 0,
            "missing_vendor": 1,
        },
    ),
    (
        "vendor",
        {
            "status": "prospect",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_contact_email": 0,
            "missing_contact_email": 1,
        },
    ),
    ("purchase_order", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_facilities_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0


FRESHNESS = [
    ("site", "planned"),
    ("workstation", "available"),
    ("headset_asset", "in_stock"),
    ("software_license", "active"),
    ("vendor", "prospect"),
    ("purchase_order", "draft"),
]


@pytest.mark.parametrize("entity,status", FRESHNESS)
def test_facilities_freshness_bands_exact(store, seeder, monkeypatch, entity, status):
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
    ("site", "planned", "SIT", ["capacity_seats"]),
    ("workstation", "available", "WKS", []),
    ("headset_asset", "in_stock", "HED", ["cost"]),
    ("software_license", "active", "LIC", ["seats", "annual_cost"]),
    ("vendor", "prospect", "VEN", ["payment_terms_days"]),
    ("purchase_order", "draft", "PUR", ["amount"]),
]


@pytest.mark.parametrize("entity,status,prefix,numeric", WEEKDAY)
def test_facilities_weekday_and_code_span_exact(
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
    ("site", "planned"),
    ("workstation", "available"),
    ("headset_asset", "in_stock"),
    ("software_license", "active"),
    ("vendor", "prospect"),
    ("purchase_order", "draft"),
]


@pytest.mark.parametrize("entity,status", NOTES)
def test_facilities_notes_profile_exact(store, seeder, monkeypatch, entity, status):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity, notes="checked the facilities queue twice")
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
        "workstation",
        {
            "status": "available",
            "records": 1,
            "linked_site": 1,
            "targets_site": 1,
            "linked_agent": 0,
            "targets_agent": 0,
        },
    ),
    ("headset_asset", {"status": "in_stock", "records": 1, "linked_agent": 0, "targets_agent": 0}),
    (
        "software_license",
        {"status": "active", "records": 1, "linked_vendor": 0, "targets_vendor": 0},
    ),
    ("purchase_order", {"status": "draft", "records": 1, "linked_vendor": 1, "targets_vendor": 1}),
]


@pytest.mark.parametrize("entity,expected", REF_COVERAGE)
def test_facilities_ref_coverage_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity)
    result = report_result(store, f"{entity}_ref_coverage_profile")
    assert result["rows"] == [expected]


def test_site_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "site_completeness_profile")
    assert code == 0 and payload["report"] == "site_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "site_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "site_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "site_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "site_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_workstation_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "workstation_completeness_profile")
    assert code == 0 and payload["report"] == "workstation_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "workstation_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "workstation_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "workstation_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "workstation_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_headset_asset_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "headset_asset_completeness_profile")
    assert code == 0 and payload["report"] == "headset_asset_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "headset_asset_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "headset_asset_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "headset_asset_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "headset_asset_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_software_license_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "software_license_completeness_profile")
    assert code == 0 and payload["report"] == "software_license_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "software_license_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "software_license_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "software_license_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "software_license_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_vendor_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "vendor_completeness_profile")
    assert code == 0 and payload["report"] == "vendor_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "vendor_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "vendor_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "vendor_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "vendor_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_purchase_order_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "purchase_order_completeness_profile")
    assert code == 0 and payload["report"] == "purchase_order_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "purchase_order_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "purchase_order_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "purchase_order_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "purchase_order_notes_profile")
    assert code == 0 and payload["row_count"] == 0


SCENARIO = [
    "site",
    "workstation",
    "headset_asset",
    "software_license",
    "vendor",
    "purchase_order",
]


@pytest.mark.parametrize("entity", SCENARIO)
def test_facilities_profile_scenario_totals(store, seeder, monkeypatch, entity):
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


def test_facilities_profile_param_refusals(store):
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
