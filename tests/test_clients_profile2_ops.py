"""Second profile depth tests for the clients group."""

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

ENTITIES = group_entities("clients")
PINNED = "2026-01-15T10:00:00+00:00"


def test_clients_profile2_reports_registered(store):
    names = profile2_reports("clients")
    assert len(names) == len(ENTITIES) * 6 - 2
    for entity in ENTITIES:
        assert f"{entity}_lifecycle_profile2" in names
        assert f"{entity}_text_span_profile2" in names
        assert f"{entity}_flag_mix_profile2" in names
        assert f"{entity}_status_age_profile2" in names


def test_clients_profile2_reports_empty_quiet(store):
    for name in profile2_reports("clients"):
        params = {"as_of": "2026-01-15"} if ("date_span" in name or "status_age" in name) else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name


LIFECYCLE = [
    ("client", "prospect"),
    ("contract", "draft"),
    ("rate_card", "draft"),
    ("client_invoice", "draft"),
    ("invoice_line", "open"),
    ("credit_note", "draft"),
]


@pytest.mark.parametrize("entity,status", LIFECYCLE)
def test_clients_lifecycle_exact(store, seeder, monkeypatch, entity, status):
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
    ("client", "prospect", "name", []),
    ("contract", "draft", "name", []),
    ("rate_card", "draft", "name", []),
    ("client_invoice", "draft", "contract", []),
    ("invoice_line", "open", "invoice", []),
    ("credit_note", "draft", "invoice", []),
]


@pytest.mark.parametrize("entity,status,label,flags", TEXT_FLAG)
def test_clients_text_span_and_flag_mix_exact(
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
    ("client", "prospect", None, "credit_limit"),
    ("contract", "draft", "starts_on", "monthly_fee"),
    ("rate_card", "draft", "effective_from", "per_minute"),
    ("client_invoice", "draft", "period_start", "subtotal"),
    ("invoice_line", "open", None, "quantity"),
    ("credit_note", "draft", "issued_on", "amount"),
]


@pytest.mark.parametrize("entity,status,dated,numeric", DATE_NUMERIC)
def test_clients_date_span_numeric_bands_status_age_exact(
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


def test_client_profile2_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "client_lifecycle_profile2")
    assert code == 0 and payload["report"] == "client_lifecycle_profile2"
    assert payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "client_text_span_profile2")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "client_flag_mix_profile2")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "client_status_age_profile2", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0


def test_contract_profile2_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "contract_lifecycle_profile2")
    assert code == 0 and payload["report"] == "contract_lifecycle_profile2"
    assert payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "contract_text_span_profile2")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "contract_flag_mix_profile2")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "contract_status_age_profile2", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0


def test_rate_card_profile2_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "rate_card_lifecycle_profile2")
    assert code == 0 and payload["report"] == "rate_card_lifecycle_profile2"
    assert payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "rate_card_text_span_profile2")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "rate_card_flag_mix_profile2")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "rate_card_status_age_profile2", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0


def test_client_invoice_profile2_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "client_invoice_lifecycle_profile2")
    assert code == 0 and payload["report"] == "client_invoice_lifecycle_profile2"
    assert payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "client_invoice_text_span_profile2")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "client_invoice_flag_mix_profile2")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "client_invoice_status_age_profile2", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0


def test_invoice_line_profile2_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "invoice_line_lifecycle_profile2")
    assert code == 0 and payload["report"] == "invoice_line_lifecycle_profile2"
    assert payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "invoice_line_text_span_profile2")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "invoice_line_flag_mix_profile2")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "invoice_line_status_age_profile2", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0


def test_credit_note_profile2_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "credit_note_lifecycle_profile2")
    assert code == 0 and payload["report"] == "credit_note_lifecycle_profile2"
    assert payload["rows"] == []
    code, payload, _ = run_json(db_path, capsys, "report", "credit_note_text_span_profile2")
    assert code == 0 and payload["row_count"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "credit_note_flag_mix_profile2")
    assert code == 0 and payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "credit_note_status_age_profile2", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0


SCENARIO = [
    "client",
    "contract",
    "rate_card",
    "client_invoice",
    "invoice_line",
    "credit_note",
]


@pytest.mark.parametrize("entity", SCENARIO)
def test_clients_profile2_scenario_totals(store, seeder, monkeypatch, entity):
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


def test_clients_profile2_param_refusals(store):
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
