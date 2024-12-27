"""Audit depth tests for the interactions group: exact ledgers and guarded moves."""

from __future__ import annotations

import pytest

from harness import act, move_record, refused, report_result

REPORTS = [
    "call_status_ledger_audit",
    "call_by_caller_number_audit",
    "call_numeric_profile_audit",
    "call_started_at_horizon_audit",
    "call_reference_audit",
    "interaction_status_ledger_audit",
    "interaction_by_channel_audit",
    "interaction_numeric_profile_audit",
    "interaction_started_at_horizon_audit",
    "interaction_reference_audit",
    "callback_status_ledger_audit",
    "callback_by_phone_number_audit",
    "callback_numeric_profile_audit",
    "callback_due_at_horizon_audit",
    "callback_reference_audit",
    "ticket_status_ledger_audit",
    "ticket_by_subject_audit",
    "ticket_opened_at_horizon_audit",
    "ticket_reference_audit",
    "escalation_status_ledger_audit",
    "escalation_by_reason_audit",
    "escalation_numeric_profile_audit",
    "escalation_raised_at_horizon_audit",
    "escalation_reference_audit",
    "survey_response_status_ledger_audit",
    "survey_response_by_comment_audit",
    "survey_response_numeric_profile_audit",
    "survey_response_received_at_horizon_audit",
    "survey_response_reference_audit",
]
ENTITIES = ["call", "interaction", "callback", "ticket", "escalation", "survey_response"]
ACTIONS = [
    ("call_audit_abandoned_guard", "call", ["ringing", "answered", "completed"], "abandoned"),
    ("interaction_audit_closed_guard", "interaction", ["pending", "resolved"], "closed"),
    ("callback_audit_cancelled_guard", "callback", ["due", "failed"], "cancelled"),
    (
        "ticket_audit_closed_guard",
        "ticket",
        ["assigned", "in_progress", "waiting", "resolved"],
        "closed",
    ),
    ("escalation_audit_resolved_guard", "escalation", ["acknowledged"], "resolved"),
    ("survey_response_audit_actioned_guard", "survey_response", ["reviewed"], "actioned"),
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
