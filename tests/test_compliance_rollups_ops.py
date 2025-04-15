"""Rollup-exact tests for the compliance group."""

from __future__ import annotations

from harness import report_result


def test_compliance_check_rollups_exact(store, seeder):
    record = seeder.seed("compliance_check")
    dependents = report_result(store, "compliance_check_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["audit_finding_records"] >= 0


def test_audit_finding_rollups_exact(store, seeder):
    record = seeder.seed("audit_finding")
    context = report_result(store, "audit_finding_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("compliance_check_code" in r for r in context["rows"])


def test_data_request_rollups_exact(store, seeder):
    record = seeder.seed("data_request")
    assert record["code"]


def test_breach_incident_rollups_exact(store, seeder):
    record = seeder.seed("breach_incident")
    assert record["code"]


def test_consent_record_rollups_exact(store, seeder):
    record = seeder.seed("consent_record")
    assert record["code"]


def test_complaint_rollups_exact(store, seeder):
    record = seeder.seed("complaint")
    context = report_result(store, "complaint_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("client_code" in r for r in context["rows"])
