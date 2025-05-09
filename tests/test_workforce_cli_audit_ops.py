"""CLI leaves for workforce audit reports."""

from __future__ import annotations

from harness import run_json


def test_forecast_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "forecast_status_ledger_audit")
    assert code == 0 and payload["report"] == "forecast_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "forecast_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "forecast_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_staffing_plan_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "staffing_plan_status_ledger_audit")
    assert code == 0 and payload["report"] == "staffing_plan_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "staffing_plan_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "staffing_plan_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_adherence_event_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "adherence_event_status_ledger_audit")
    assert code == 0 and payload["report"] == "adherence_event_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "adherence_event_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "adherence_event_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_aux_code_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "aux_code_status_ledger_audit")
    assert code == 0 and payload["report"] == "aux_code_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "aux_code_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "aux_code_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_break_entry_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "break_entry_status_ledger_audit")
    assert code == 0 and payload["report"] == "break_entry_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "break_entry_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "break_entry_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_service_snapshot_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "service_snapshot_status_ledger_audit")
    assert code == 0 and payload["report"] == "service_snapshot_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "service_snapshot_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "service_snapshot_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0
