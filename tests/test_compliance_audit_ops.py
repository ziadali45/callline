"""Audit depth tests for the compliance group: exact ledgers and guarded moves."""

from __future__ import annotations

import pytest

from harness import act, audit_reports, group_entities, move_record, refused, report_result

REPORTS = audit_reports("compliance")
ENTITIES = group_entities("compliance")
ACTIONS = [
    (
        "compliance_check_audit_waived_guard",
        "compliance_check",
        ["in_progress", "passed", "failed"],
        "waived",
    ),
    (
        "audit_finding_audit_accepted_risk_guard",
        "audit_finding",
        ["in_progress", "resolved"],
        "accepted_risk",
    ),
    ("data_request_audit_rejected_guard", "data_request", ["in_progress", "fulfilled"], "rejected"),
    ("breach_incident_audit_closed_guard", "breach_incident", ["contained", "notified"], "closed"),
    ("consent_record_audit_expired_guard", "consent_record", ["withdrawn"], "expired"),
    (
        "complaint_audit_closed_guard",
        "complaint",
        ["investigating", "upheld", "rejected"],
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
