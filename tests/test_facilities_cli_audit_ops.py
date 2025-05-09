"""CLI leaves for facilities audit reports."""

from __future__ import annotations

from harness import run_json


def test_site_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "site_status_ledger_audit")
    assert code == 0 and payload["report"] == "site_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "site_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "site_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_workstation_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "workstation_status_ledger_audit")
    assert code == 0 and payload["report"] == "workstation_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "workstation_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "workstation_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_headset_asset_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "headset_asset_status_ledger_audit")
    assert code == 0 and payload["report"] == "headset_asset_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "headset_asset_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "headset_asset_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_software_license_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "software_license_status_ledger_audit")
    assert code == 0 and payload["report"] == "software_license_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "software_license_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "software_license_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_vendor_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "vendor_status_ledger_audit")
    assert code == 0 and payload["report"] == "vendor_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "vendor_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "vendor_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_purchase_order_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "purchase_order_status_ledger_audit")
    assert code == 0 and payload["report"] == "purchase_order_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "purchase_order_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "purchase_order_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0
