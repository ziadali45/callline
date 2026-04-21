"""Dependent rollups and second-edge guards for the compliance group."""

from __future__ import annotations

import pytest

from harness import (
    assert_dependents_empty,
    assert_dependents_seeded,
    assert_ledger_exact,
    assert_second_edge,
)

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
    assert_dependents_empty(store, REPORTS)


def test_dependents_reports_seeded(store, seeder):
    assert_dependents_seeded(store, seeder, ENTITIES, REPORTS)


@pytest.mark.parametrize("name,entity,allowed,target", ACTIONS)
def test_second_edge_guarded_move(store, seeder, name, entity, allowed, target):
    assert_second_edge(store, seeder, name, entity, allowed, target)


@pytest.mark.parametrize("entity", ENTITIES)
def test_dependents_ledger_exact(store, seeder, entity):
    assert_ledger_exact(store, seeder, entity)
