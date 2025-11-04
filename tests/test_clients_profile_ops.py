"""Profile depth tests for the clients group: exact profile ledgers."""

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

ENTITIES = group_entities("clients")
PINNED = "2026-01-15T10:00:00+00:00"


def test_clients_profile_reports_registered(store):
    names = profile_reports("clients")
    assert len(names) == len(ENTITIES) * 6 - 1
    for entity in ENTITIES:
        assert f"{entity}_completeness_profile" in names
        assert f"{entity}_freshness_profile" in names
        assert f"{entity}_weekday_profile" in names
        assert f"{entity}_code_span_profile" in names
        assert f"{entity}_notes_profile" in names


def test_clients_profile_reports_empty_quiet(store):
    for name in profile_reports("clients"):
        params = {"as_of": "2026-01-15"} if "freshness" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name
        assert result["row_count"] == 0, name


COMPLETENESS = [
    (
        "client",
        {
            "status": "prospect",
            "records": 1,
            "with_notes": 0,
            "without_notes": 1,
            "filled_contact_name": 0,
            "missing_contact_name": 1,
            "filled_contact_email": 0,
            "missing_contact_email": 1,
            "filled_account_manager": 0,
            "missing_account_manager": 1,
        },
    ),
    ("contract", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("rate_card", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("client_invoice", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("invoice_line", {"status": "open", "records": 1, "with_notes": 0, "without_notes": 1}),
    ("credit_note", {"status": "draft", "records": 1, "with_notes": 0, "without_notes": 1}),
]


@pytest.mark.parametrize("entity,expected", COMPLETENESS)
def test_clients_completeness_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    assert record["status"] == expected["status"]
    result = report_result(store, f"{entity}_completeness_profile")
    assert result["rows"] == [expected]
    assert result["alerts"] == 0


FRESHNESS = [
    ("client", "prospect"),
    ("contract", "draft"),
    ("rate_card", "draft"),
    ("client_invoice", "draft"),
    ("invoice_line", "open"),
    ("credit_note", "draft"),
]


@pytest.mark.parametrize("entity,status", FRESHNESS)
def test_clients_freshness_bands_exact(store, seeder, monkeypatch, entity, status):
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
    ("client", "prospect", "CLI", ["credit_limit"]),
    ("contract", "draft", "CON", ["monthly_fee", "seat_commitment", "service_hours"]),
    ("rate_card", "draft", "RAT", ["per_minute", "per_ticket", "after_hours_uplift"]),
    ("client_invoice", "draft", "INV", ["subtotal", "tax", "total"]),
    ("invoice_line", "open", "INL", ["quantity", "unit_price", "amount"]),
    ("credit_note", "draft", "CRN", ["amount"]),
]


@pytest.mark.parametrize("entity,status,prefix,numeric", WEEKDAY)
def test_clients_weekday_and_code_span_exact(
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
    ("client", "prospect"),
    ("contract", "draft"),
    ("rate_card", "draft"),
    ("client_invoice", "draft"),
    ("invoice_line", "open"),
    ("credit_note", "draft"),
]


@pytest.mark.parametrize("entity,status", NOTES)
def test_clients_notes_profile_exact(store, seeder, monkeypatch, entity, status):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity, notes="checked the clients queue twice")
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
    ("contract", {"status": "draft", "records": 1, "linked_client": 1, "targets_client": 1}),
    ("rate_card", {"status": "draft", "records": 1, "linked_contract": 1, "targets_contract": 1}),
    (
        "client_invoice",
        {"status": "draft", "records": 1, "linked_contract": 1, "targets_contract": 1},
    ),
    ("invoice_line", {"status": "open", "records": 1, "linked_invoice": 1, "targets_invoice": 1}),
    ("credit_note", {"status": "draft", "records": 1, "linked_invoice": 1, "targets_invoice": 1}),
]


@pytest.mark.parametrize("entity,expected", REF_COVERAGE)
def test_clients_ref_coverage_exact(store, seeder, monkeypatch, entity, expected):
    pin_clock(monkeypatch, PINNED)
    seeder.seed(entity)
    result = report_result(store, f"{entity}_ref_coverage_profile")
    assert result["rows"] == [expected]


def test_client_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "client_completeness_profile")
    assert code == 0 and payload["report"] == "client_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "client_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "client_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "client_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "client_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_contract_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "contract_completeness_profile")
    assert code == 0 and payload["report"] == "contract_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "contract_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "contract_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "contract_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "contract_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_rate_card_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "rate_card_completeness_profile")
    assert code == 0 and payload["report"] == "rate_card_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "rate_card_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "rate_card_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "rate_card_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "rate_card_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_client_invoice_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "client_invoice_completeness_profile")
    assert code == 0 and payload["report"] == "client_invoice_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "client_invoice_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "client_invoice_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "client_invoice_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "client_invoice_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_invoice_line_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "invoice_line_completeness_profile")
    assert code == 0 and payload["report"] == "invoice_line_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "invoice_line_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "invoice_line_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "invoice_line_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "invoice_line_notes_profile")
    assert code == 0 and payload["row_count"] == 0


def test_credit_note_profile_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "credit_note_completeness_profile")
    assert code == 0 and payload["report"] == "credit_note_completeness_profile"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "credit_note_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "credit_note_weekday_profile")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "credit_note_code_span_profile")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "credit_note_notes_profile")
    assert code == 0 and payload["row_count"] == 0


SCENARIO = [
    "client",
    "contract",
    "rate_card",
    "client_invoice",
    "invoice_line",
    "credit_note",
]


@pytest.mark.parametrize("entity", SCENARIO)
def test_clients_profile_scenario_totals(store, seeder, monkeypatch, entity):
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


def test_clients_profile_param_refusals(store):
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
