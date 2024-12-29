"""Audit depth tests for the quality group: exact ledgers and guarded moves."""

from __future__ import annotations

import pytest

from harness import act, move_record, refused, report_result

REPORTS = [
    "qa_criterion_status_ledger_audit",
    "qa_criterion_by_name_audit",
    "qa_criterion_numeric_profile_audit",
    "qa_evaluation_status_ledger_audit",
    "qa_evaluation_by_notes_summary_audit",
    "qa_evaluation_numeric_profile_audit",
    "qa_evaluation_evaluated_at_horizon_audit",
    "qa_evaluation_reference_audit",
    "coaching_session_status_ledger_audit",
    "coaching_session_by_topic_audit",
    "coaching_session_scheduled_at_horizon_audit",
    "coaching_session_reference_audit",
    "training_course_status_ledger_audit",
    "training_course_by_name_audit",
    "training_course_numeric_profile_audit",
    "training_course_reference_audit",
    "training_enrollment_status_ledger_audit",
    "training_enrollment_numeric_profile_audit",
    "training_enrollment_enrolled_on_horizon_audit",
    "training_enrollment_reference_audit",
    "performance_review_status_ledger_audit",
    "performance_review_numeric_profile_audit",
    "performance_review_period_start_horizon_audit",
    "performance_review_reference_audit",
]
ENTITIES = [
    "qa_criterion",
    "qa_evaluation",
    "coaching_session",
    "training_course",
    "training_enrollment",
    "performance_review",
]
ACTIONS = [
    ("qa_criterion_audit_retired_guard", "qa_criterion", ["active"], "retired"),
    (
        "qa_evaluation_audit_calibrated_guard",
        "qa_evaluation",
        ["submitted", "disputed"],
        "calibrated",
    ),
    ("coaching_session_audit_cancelled_guard", "coaching_session", ["missed"], "cancelled"),
    (
        "training_course_audit_archived_guard",
        "training_course",
        ["open", "running", "completed"],
        "archived",
    ),
    (
        "training_enrollment_audit_dropped_guard",
        "training_enrollment",
        ["attending", "passed", "failed"],
        "dropped",
    ),
    (
        "performance_review_audit_closed_guard",
        "performance_review",
        ["shared", "acknowledged"],
        "closed",
    ),
]


def test_audit_reports_empty_quiet(store):
    for name in REPORTS:
        params = {"as_of": "2026-01-15"} if "horizon" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name


def test_audit_status_ledgers_exact(store, seeder):
    for entity in ENTITIES:
        record = seeder.seed(entity)
        result = report_result(store, f"{entity}_status_ledger_audit")
        rows = [row for row in result["rows"] if row["status"] == record["status"]]
        assert rows and rows[0]["records"] >= 1, entity
        assert sum(row["share_bp"] for row in result["rows"]) >= 9990, entity
        assert rows[0]["codes"] == rows[0]["records"], entity


def test_audit_reports_seeded_rows(store, seeder):
    for entity in ENTITIES:
        seeder.seed(entity)
    for name in REPORTS:
        params = {"as_of": "2026-01-15"} if "horizon" in name else {}
        result = report_result(store, name, **params)
        assert result["row_count"] >= 1, name
        assert all("records" in row for row in result["rows"]), name


@pytest.mark.parametrize("name,entity,path,target", ACTIONS)
def test_audit_guarded_move(store, seeder, name, entity, path, target):
    record = seeder.seed(entity)
    for step in path:
        record = move_record(store, entity, record, step)
    result = act(store, name, **{entity: record["code"], "reason": "audit review complete"})
    assert result["status"] == target
    assert result[entity] == record["code"]


@pytest.mark.parametrize("name,entity,path,target", ACTIONS)
def test_audit_guarded_move_refusals(store, seeder, name, entity, path, target):
    record = seeder.seed(entity)
    refused(
        f"{entity}_reason_short",
        act,
        store,
        name,
        **{entity: record["code"], "reason": "short"},
    )
