"""Dependent rollups and second-edge guards for the compliance group."""

from __future__ import annotations

import pytest

from harness import act, refused, report_result

REPORTS = [
    "compliance_check_dependents_audit",
    "audit_finding_parent_context_audit",
    "complaint_parent_context_audit",
]
ENTITIES = [
    "compliance_check",
    "audit_finding",
    "data_request",
    "breach_incident",
    "consent_record",
    "complaint",
]
ACTIONS = [
    ("compliance_check_audit_in_progress_guard", "compliance_check", "scheduled", "in_progress"),
    ("audit_finding_audit_in_progress_guard", "audit_finding", "open", "in_progress"),
    ("data_request_audit_in_progress_guard", "data_request", "received", "in_progress"),
    ("breach_incident_audit_contained_guard", "breach_incident", "reported", "contained"),
    ("consent_record_audit_withdrawn_guard", "consent_record", "active", "withdrawn"),
    ("complaint_audit_investigating_guard", "complaint", "received", "investigating"),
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


def test_compliance_check_dependents_exact(store, seeder):
    record = seeder.seed("compliance_check")
    ledger = report_result(store, "compliance_check_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_audit_finding_dependents_exact(store, seeder):
    record = seeder.seed("audit_finding")
    ledger = report_result(store, "audit_finding_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_data_request_dependents_exact(store, seeder):
    record = seeder.seed("data_request")
    ledger = report_result(store, "data_request_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_breach_incident_dependents_exact(store, seeder):
    record = seeder.seed("breach_incident")
    ledger = report_result(store, "breach_incident_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_consent_record_dependents_exact(store, seeder):
    record = seeder.seed("consent_record")
    ledger = report_result(store, "consent_record_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_complaint_dependents_exact(store, seeder):
    record = seeder.seed("complaint")
    ledger = report_result(store, "complaint_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]
