"""CLI leaves for compliance audit reports."""

from __future__ import annotations

from harness import run_json


def test_compliance_check_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "compliance_check_status_ledger_audit")
    assert code == 0 and payload["report"] == "compliance_check_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "compliance_check_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "compliance_check_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_audit_finding_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "audit_finding_status_ledger_audit")
    assert code == 0 and payload["report"] == "audit_finding_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "audit_finding_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "audit_finding_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_data_request_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "data_request_status_ledger_audit")
    assert code == 0 and payload["report"] == "data_request_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "data_request_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "data_request_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_breach_incident_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "breach_incident_status_ledger_audit")
    assert code == 0 and payload["report"] == "breach_incident_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "breach_incident_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "breach_incident_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_consent_record_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "consent_record_status_ledger_audit")
    assert code == 0 and payload["report"] == "consent_record_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "consent_record_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "consent_record_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_complaint_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "complaint_status_ledger_audit")
    assert code == 0 and payload["report"] == "complaint_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "complaint_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "complaint_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0
