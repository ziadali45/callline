"""CLI leaves for finance audit reports."""

from __future__ import annotations

from harness import run_json


def test_budget_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "budget_status_ledger_audit")
    assert code == 0 and payload["report"] == "budget_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "budget_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "budget_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_expense_claim_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "expense_claim_status_ledger_audit")
    assert code == 0 and payload["report"] == "expense_claim_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "expense_claim_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "expense_claim_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_payroll_run_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "payroll_run_status_ledger_audit")
    assert code == 0 and payload["report"] == "payroll_run_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "payroll_run_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "payroll_run_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_timesheet_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "timesheet_status_ledger_audit")
    assert code == 0 and payload["report"] == "timesheet_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "timesheet_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "timesheet_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_bonus_award_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "bonus_award_status_ledger_audit")
    assert code == 0 and payload["report"] == "bonus_award_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "bonus_award_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "bonus_award_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_referral_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "referral_status_ledger_audit")
    assert code == 0 and payload["report"] == "referral_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "referral_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "referral_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0
