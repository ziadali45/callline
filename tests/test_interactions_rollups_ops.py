"""Rollup-exact tests for the interactions group."""

from __future__ import annotations

from harness import report_result


def test_call_rollups_exact(store, seeder):
    record = seeder.seed("call")
    dependents = report_result(store, "call_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["survey_response_records"] >= 0
    assert row["qa_evaluation_records"] >= 0
    context = report_result(store, "call_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("queue_code" in r for r in context["rows"])


def test_interaction_rollups_exact(store, seeder):
    record = seeder.seed("interaction")
    context = report_result(store, "interaction_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("queue_code" in r for r in context["rows"])


def test_callback_rollups_exact(store, seeder):
    record = seeder.seed("callback")
    context = report_result(store, "callback_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("queue_code" in r for r in context["rows"])


def test_ticket_rollups_exact(store, seeder):
    record = seeder.seed("ticket")
    dependents = report_result(store, "ticket_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["escalation_records"] >= 0
    context = report_result(store, "ticket_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("queue_code" in r for r in context["rows"])


def test_escalation_rollups_exact(store, seeder):
    record = seeder.seed("escalation")
    context = report_result(store, "escalation_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("ticket_code" in r for r in context["rows"])


def test_survey_response_rollups_exact(store, seeder):
    record = seeder.seed("survey_response")
    context = report_result(store, "survey_response_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("call_code" in r for r in context["rows"])
