"""Dependent rollups and second-edge guards for the quality group."""

from __future__ import annotations

import pytest

from harness import act, refused, report_result

REPORTS = [
    "qa_evaluation_parent_context_audit",
    "coaching_session_parent_context_audit",
    "training_course_dependents_audit",
    "training_course_parent_context_audit",
    "training_enrollment_parent_context_audit",
    "performance_review_parent_context_audit",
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
    ("qa_criterion_audit_active_guard", "qa_criterion", "draft", "active"),
    ("qa_evaluation_audit_submitted_guard", "qa_evaluation", "draft", "submitted"),
    ("coaching_session_audit_completed_guard", "coaching_session", "scheduled", "completed"),
    ("training_course_audit_open_guard", "training_course", "draft", "open"),
    ("training_enrollment_audit_attending_guard", "training_enrollment", "enrolled", "attending"),
    ("performance_review_audit_shared_guard", "performance_review", "draft", "shared"),
]


def test_dependents_reports_empty_quiet(store):
    for name in REPORTS:
        result = report_result(store, name)
        assert result["rows"] == [] and result["alerts"] == 0, name


def test_dependents_reports_seeded(store, seeder):
    for entity in ENTITIES:
        seeder.seed(entity)
    for name in REPORTS:
        result = report_result(store, name)
        assert result["row_count"] >= 1, name
        assert all("records" in row for row in result["rows"]), name
        assert sum(row["records"] for row in result["rows"]) >= 1, name


@pytest.mark.parametrize("name,entity,allowed,target", ACTIONS)
def test_second_edge_guarded_move(store, seeder, name, entity, allowed, target):
    record = seeder.seed(entity)
    assert record["status"] == allowed
    result = act(store, name, **{entity: record["code"], "reason": "dependent review done"})
    assert result["status"] == target and result[entity] == record["code"]
    refused(
        f"{entity}_not_{allowed}",
        act,
        store,
        name,
        **{entity: record["code"], "reason": "dependent review done"},
    )


def test_qa_criterion_dependents_exact(store, seeder):
    record = seeder.seed("qa_criterion")
    ledger = report_result(store, "qa_criterion_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_qa_evaluation_dependents_exact(store, seeder):
    record = seeder.seed("qa_evaluation")
    ledger = report_result(store, "qa_evaluation_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_coaching_session_dependents_exact(store, seeder):
    record = seeder.seed("coaching_session")
    ledger = report_result(store, "coaching_session_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_training_course_dependents_exact(store, seeder):
    record = seeder.seed("training_course")
    ledger = report_result(store, "training_course_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_training_enrollment_dependents_exact(store, seeder):
    record = seeder.seed("training_enrollment")
    ledger = report_result(store, "training_enrollment_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_performance_review_dependents_exact(store, seeder):
    record = seeder.seed("performance_review")
    ledger = report_result(store, "performance_review_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]
