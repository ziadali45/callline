"""Audit depth tests for the compliance group: exact ledgers and guarded moves."""

from __future__ import annotations

import pytest

from harness import (
    assert_audit_empty,
    assert_audit_ledgers,
    assert_audit_seeded,
    assert_guarded_move,
    assert_guarded_refusal,
    audit_reports,
    group_entities,
)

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
    assert_audit_empty(store, REPORTS)


def test_audit_status_ledgers_exact(store, seeder):
    assert_audit_ledgers(store, seeder, ENTITIES)


def test_audit_reports_seeded_rows(store, seeder):
    assert_audit_seeded(store, seeder, ENTITIES, REPORTS)


@pytest.mark.parametrize("name,entity,path,target", ACTIONS)
def test_audit_guarded_move(store, seeder, name, entity, path, target):
    assert_guarded_move(store, seeder, name, entity, path, target)


@pytest.mark.parametrize("name,entity,path,target", ACTIONS)
def test_audit_guarded_move_refusals(store, seeder, name, entity, path, target):
    assert_guarded_refusal(store, seeder, name, entity)
