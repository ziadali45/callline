"""CLI leaves for people audit reports."""

from __future__ import annotations

from harness import run_json


def test_agent_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "agent_status_ledger_audit")
    assert code == 0 and payload["report"] == "agent_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "agent_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "agent_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_team_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "team_status_ledger_audit")
    assert code == 0 and payload["report"] == "team_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "team_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "team_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_team_member_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "team_member_status_ledger_audit")
    assert code == 0 and payload["report"] == "team_member_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "team_member_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "team_member_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_agent_skill_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "agent_skill_status_ledger_audit")
    assert code == 0 and payload["report"] == "agent_skill_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "agent_skill_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "agent_skill_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_shift_pattern_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "shift_pattern_status_ledger_audit")
    assert code == 0 and payload["report"] == "shift_pattern_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "shift_pattern_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "shift_pattern_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_roster_entry_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "roster_entry_status_ledger_audit")
    assert code == 0 and payload["report"] == "roster_entry_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "roster_entry_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "roster_entry_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0
