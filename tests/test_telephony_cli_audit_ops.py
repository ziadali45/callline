"""CLI leaves for telephony audit reports."""

from __future__ import annotations

from harness import run_json


def test_trunk_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "trunk_status_ledger_audit")
    assert code == 0 and payload["report"] == "trunk_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "trunk_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "trunk_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_extension_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "extension_status_ledger_audit")
    assert code == 0 and payload["report"] == "extension_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "extension_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "extension_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_ivr_flow_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "ivr_flow_status_ledger_audit")
    assert code == 0 and payload["report"] == "ivr_flow_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "ivr_flow_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "ivr_flow_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_ivr_node_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "ivr_node_status_ledger_audit")
    assert code == 0 and payload["report"] == "ivr_node_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "ivr_node_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "ivr_node_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_recording_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "recording_status_ledger_audit")
    assert code == 0 and payload["report"] == "recording_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "recording_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "recording_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_retention_policy_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "retention_policy_status_ledger_audit")
    assert code == 0 and payload["report"] == "retention_policy_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "retention_policy_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "retention_policy_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0
