"""Scenario-exact audit tests for the interactions group."""

from __future__ import annotations

from harness import report_result


def test_call_scenario_exact(store, seeder):
    record = seeder.seed("call")
    ledger = report_result(store, "call_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "call_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "call_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_wait_seconds"] >= (record["wait_seconds"] or 0)
    assert profile["total_talk_seconds"] >= (record["talk_seconds"] or 0)


def test_interaction_scenario_exact(store, seeder):
    record = seeder.seed("interaction")
    ledger = report_result(store, "interaction_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "interaction_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "interaction_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_first_response_seconds"] >= (record["first_response_seconds"] or 0)


def test_callback_scenario_exact(store, seeder):
    record = seeder.seed("callback")
    ledger = report_result(store, "callback_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "callback_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "callback_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_attempts"] >= (record["attempts"] or 0)


def test_ticket_scenario_exact(store, seeder):
    record = seeder.seed("ticket")
    ledger = report_result(store, "ticket_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "ticket_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])


def test_escalation_scenario_exact(store, seeder):
    record = seeder.seed("escalation")
    ledger = report_result(store, "escalation_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "escalation_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "escalation_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_level"] >= (record["level"] or 0)


def test_survey_response_scenario_exact(store, seeder):
    record = seeder.seed("survey_response")
    ledger = report_result(store, "survey_response_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "survey_response_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "survey_response_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_score"] >= (record["score"] or 0)
