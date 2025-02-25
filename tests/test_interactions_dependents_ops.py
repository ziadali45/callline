"""Dependent rollups and second-edge guards for the interactions group."""

from __future__ import annotations

import pytest

from harness import act, refused, report_result

REPORTS = [
    "call_dependents_audit",
    "call_parent_context_audit",
    "interaction_parent_context_audit",
    "callback_parent_context_audit",
    "ticket_dependents_audit",
    "ticket_parent_context_audit",
    "escalation_parent_context_audit",
    "survey_response_parent_context_audit",
]
ENTITIES = ["call", "interaction", "callback", "ticket", "escalation", "survey_response"]
ACTIONS = [
    ("call_audit_ringing_guard", "call", "queued", "ringing"),
    ("interaction_audit_pending_guard", "interaction", "open", "pending"),
    ("callback_audit_due_guard", "callback", "scheduled", "due"),
    ("ticket_audit_assigned_guard", "ticket", "open", "assigned"),
    ("escalation_audit_acknowledged_guard", "escalation", "raised", "acknowledged"),
    ("survey_response_audit_reviewed_guard", "survey_response", "received", "reviewed"),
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


def test_call_dependents_exact(store, seeder):
    record = seeder.seed("call")
    ledger = report_result(store, "call_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_interaction_dependents_exact(store, seeder):
    record = seeder.seed("interaction")
    ledger = report_result(store, "interaction_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_callback_dependents_exact(store, seeder):
    record = seeder.seed("callback")
    ledger = report_result(store, "callback_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_ticket_dependents_exact(store, seeder):
    record = seeder.seed("ticket")
    ledger = report_result(store, "ticket_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_escalation_dependents_exact(store, seeder):
    record = seeder.seed("escalation")
    ledger = report_result(store, "escalation_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_survey_response_dependents_exact(store, seeder):
    record = seeder.seed("survey_response")
    ledger = report_result(store, "survey_response_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]
