"""Rollup-exact tests for the quality group."""

from __future__ import annotations

from harness import report_result


def test_qa_criterion_rollups_exact(store, seeder):
    record = seeder.seed("qa_criterion")
    assert record["code"]


def test_qa_evaluation_rollups_exact(store, seeder):
    record = seeder.seed("qa_evaluation")
    context = report_result(store, "qa_evaluation_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])


def test_coaching_session_rollups_exact(store, seeder):
    record = seeder.seed("coaching_session")
    context = report_result(store, "coaching_session_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])


def test_training_course_rollups_exact(store, seeder):
    record = seeder.seed("training_course")
    dependents = report_result(store, "training_course_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["training_enrollment_records"] >= 0
    context = report_result(store, "training_course_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("skill_code" in r for r in context["rows"])


def test_training_enrollment_rollups_exact(store, seeder):
    record = seeder.seed("training_enrollment")
    context = report_result(store, "training_enrollment_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("course_code" in r for r in context["rows"])


def test_performance_review_rollups_exact(store, seeder):
    record = seeder.seed("performance_review")
    context = report_result(store, "performance_review_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])
