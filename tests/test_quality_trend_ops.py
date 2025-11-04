"""Monthly trend tests for the quality group."""

from __future__ import annotations

from harness import group_entities, report_result


def test_qa_criterion_trend_exact(store, seeder):
    record = seeder.seed("qa_criterion")
    result = report_result(store, "qa_criterion_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_qa_evaluation_trend_exact(store, seeder):
    record = seeder.seed("qa_evaluation")
    result = report_result(store, "qa_evaluation_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_coaching_session_trend_exact(store, seeder):
    record = seeder.seed("coaching_session")
    result = report_result(store, "coaching_session_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_training_course_trend_exact(store, seeder):
    record = seeder.seed("training_course")
    result = report_result(store, "training_course_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_training_enrollment_trend_exact(store, seeder):
    record = seeder.seed("training_enrollment")
    result = report_result(store, "training_enrollment_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_performance_review_trend_exact(store, seeder):
    record = seeder.seed("performance_review")
    result = report_result(store, "performance_review_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]
