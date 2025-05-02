"""CLI leaves for queues audit reports."""

from __future__ import annotations

from harness import run_json


def test_queue_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "queue_status_ledger_audit")
    assert code == 0 and payload["report"] == "queue_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "queue_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "queue_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_skill_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "skill_status_ledger_audit")
    assert code == 0 and payload["report"] == "skill_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "skill_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "skill_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_queue_skill_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "queue_skill_status_ledger_audit")
    assert code == 0 and payload["report"] == "queue_skill_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "queue_skill_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "queue_skill_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_sla_policy_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "sla_policy_status_ledger_audit")
    assert code == 0 and payload["report"] == "sla_policy_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "sla_policy_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "sla_policy_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_disposition_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "disposition_status_ledger_audit")
    assert code == 0 and payload["report"] == "disposition_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "disposition_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "disposition_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_wrapup_code_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "wrapup_code_status_ledger_audit")
    assert code == 0 and payload["report"] == "wrapup_code_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "wrapup_code_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "wrapup_code_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0
