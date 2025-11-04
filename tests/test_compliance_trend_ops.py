"""Monthly trend tests for the compliance group."""

from __future__ import annotations

from harness import group_entities, report_result


def test_compliance_check_trend_exact(store, seeder):
    record = seeder.seed("compliance_check")
    result = report_result(store, "compliance_check_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_audit_finding_trend_exact(store, seeder):
    record = seeder.seed("audit_finding")
    result = report_result(store, "audit_finding_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_data_request_trend_exact(store, seeder):
    record = seeder.seed("data_request")
    result = report_result(store, "data_request_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_breach_incident_trend_exact(store, seeder):
    record = seeder.seed("breach_incident")
    result = report_result(store, "breach_incident_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_consent_record_trend_exact(store, seeder):
    record = seeder.seed("consent_record")
    result = report_result(store, "consent_record_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_complaint_trend_exact(store, seeder):
    record = seeder.seed("complaint")
    result = report_result(store, "complaint_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]
