"""Scenario-exact audit tests for the quality group."""

from __future__ import annotations

from harness import report_result


def test_qa_criterion_scenario_exact(store, seeder):
    record = seeder.seed("qa_criterion")
    ledger = report_result(store, "qa_criterion_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "qa_criterion_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "qa_criterion_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_weight"] >= (record["weight"] or 0)


def test_qa_evaluation_scenario_exact(store, seeder):
    record = seeder.seed("qa_evaluation")
    ledger = report_result(store, "qa_evaluation_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "qa_evaluation_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "qa_evaluation_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_score"] >= (record["score"] or 0)


def test_coaching_session_scenario_exact(store, seeder):
    record = seeder.seed("coaching_session")
    ledger = report_result(store, "coaching_session_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "coaching_session_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])


def test_training_course_scenario_exact(store, seeder):
    record = seeder.seed("training_course")
    ledger = report_result(store, "training_course_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "training_course_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "training_course_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_duration_hours"] >= (record["duration_hours"] or 0)
    assert profile["total_capacity"] >= (record["capacity"] or 0)


def test_training_enrollment_scenario_exact(store, seeder):
    record = seeder.seed("training_enrollment")
    ledger = report_result(store, "training_enrollment_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "training_enrollment_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "training_enrollment_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_score"] >= (record["score"] or 0)


def test_performance_review_scenario_exact(store, seeder):
    record = seeder.seed("performance_review")
    ledger = report_result(store, "performance_review_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "performance_review_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "performance_review_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_rating"] >= (record["rating"] or 0)
