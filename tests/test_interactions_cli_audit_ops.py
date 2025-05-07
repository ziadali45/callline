"""CLI leaves for interactions audit reports."""

from __future__ import annotations

from harness import run_json


def test_call_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "call_status_ledger_audit")
    assert code == 0 and payload["report"] == "call_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "call_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "call_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_interaction_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "interaction_status_ledger_audit")
    assert code == 0 and payload["report"] == "interaction_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "interaction_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "interaction_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_callback_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "callback_status_ledger_audit")
    assert code == 0 and payload["report"] == "callback_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "callback_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "callback_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_ticket_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "ticket_status_ledger_audit")
    assert code == 0 and payload["report"] == "ticket_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "ticket_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "ticket_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_escalation_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "escalation_status_ledger_audit")
    assert code == 0 and payload["report"] == "escalation_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "escalation_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "escalation_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_survey_response_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "survey_response_status_ledger_audit")
    assert code == 0 and payload["report"] == "survey_response_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "survey_response_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "survey_response_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0
