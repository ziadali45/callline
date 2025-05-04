"""CLI leaves for scheduling audit reports."""

from __future__ import annotations

from harness import run_json


def test_shift_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "shift_status_ledger_audit")
    assert code == 0 and payload["report"] == "shift_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "shift_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "shift_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_shift_swap_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "shift_swap_status_ledger_audit")
    assert code == 0 and payload["report"] == "shift_swap_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "shift_swap_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "shift_swap_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_absence_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "absence_status_ledger_audit")
    assert code == 0 and payload["report"] == "absence_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "absence_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "absence_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_leave_request_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "leave_request_status_ledger_audit")
    assert code == 0 and payload["report"] == "leave_request_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "leave_request_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "leave_request_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_overtime_request_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "overtime_request_status_ledger_audit")
    assert code == 0 and payload["report"] == "overtime_request_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "overtime_request_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "overtime_request_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_holiday_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "holiday_status_ledger_audit")
    assert code == 0 and payload["report"] == "holiday_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "holiday_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "holiday_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0
