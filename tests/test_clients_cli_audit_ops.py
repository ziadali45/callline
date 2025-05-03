"""CLI leaves for clients audit reports."""

from __future__ import annotations

from harness import run_json


def test_client_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "client_status_ledger_audit")
    assert code == 0 and payload["report"] == "client_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "client_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "client_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_contract_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "contract_status_ledger_audit")
    assert code == 0 and payload["report"] == "contract_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "contract_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "contract_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_rate_card_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "rate_card_status_ledger_audit")
    assert code == 0 and payload["report"] == "rate_card_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "rate_card_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "rate_card_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_client_invoice_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "client_invoice_status_ledger_audit")
    assert code == 0 and payload["report"] == "client_invoice_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "client_invoice_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "client_invoice_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_invoice_line_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "invoice_line_status_ledger_audit")
    assert code == 0 and payload["report"] == "invoice_line_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "invoice_line_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "invoice_line_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_credit_note_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "credit_note_status_ledger_audit")
    assert code == 0 and payload["report"] == "credit_note_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "credit_note_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "credit_note_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0
