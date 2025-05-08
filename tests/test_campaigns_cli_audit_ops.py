"""CLI leaves for campaigns audit reports."""

from __future__ import annotations

from harness import run_json


def test_campaign_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "campaign_status_ledger_audit")
    assert code == 0 and payload["report"] == "campaign_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "campaign_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "campaign_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_campaign_list_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "campaign_list_status_ledger_audit")
    assert code == 0 and payload["report"] == "campaign_list_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "campaign_list_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "campaign_list_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_lead_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "lead_status_ledger_audit")
    assert code == 0 and payload["report"] == "lead_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "lead_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "lead_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_lead_attempt_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "lead_attempt_status_ledger_audit")
    assert code == 0 and payload["report"] == "lead_attempt_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "lead_attempt_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "lead_attempt_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_script_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "script_status_ledger_audit")
    assert code == 0 and payload["report"] == "script_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "script_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "script_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_knowledge_article_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "knowledge_article_status_ledger_audit")
    assert code == 0 and payload["report"] == "knowledge_article_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "knowledge_article_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "knowledge_article_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0
