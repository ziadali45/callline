"""CLI leaves for quality audit reports."""

from __future__ import annotations

from harness import run_json


def test_qa_criterion_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "qa_criterion_status_ledger_audit")
    assert code == 0 and payload["report"] == "qa_criterion_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "qa_criterion_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "qa_criterion_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_qa_evaluation_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "qa_evaluation_status_ledger_audit")
    assert code == 0 and payload["report"] == "qa_evaluation_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "qa_evaluation_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "qa_evaluation_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_coaching_session_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "coaching_session_status_ledger_audit")
    assert code == 0 and payload["report"] == "coaching_session_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "coaching_session_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "coaching_session_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_training_course_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "training_course_status_ledger_audit")
    assert code == 0 and payload["report"] == "training_course_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "training_course_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "training_course_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0


def test_training_enrollment_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(
        db_path, capsys, "report", "training_enrollment_status_ledger_audit"
    )
    assert code == 0 and payload["report"] == "training_enrollment_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "training_enrollment_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(
        db_path, capsys, "report", "training_enrollment_monthly_trend_audit"
    )
    assert code == 0 and payload["row_count"] == 0


def test_performance_review_audit_cli_leaves(db_path, capsys):
    code, payload, _ = run_json(db_path, capsys, "report", "performance_review_status_ledger_audit")
    assert code == 0 and payload["report"] == "performance_review_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", "performance_review_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", "performance_review_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0
