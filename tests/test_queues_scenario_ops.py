"""Scenario-exact audit tests for the queues group."""

from __future__ import annotations

from harness import report_result


def test_queue_scenario_exact(store, seeder):
    record = seeder.seed("queue")
    ledger = report_result(store, "queue_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "queue_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "queue_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_priority"] >= record["priority"]
    assert profile["total_target_answer_seconds"] >= record["target_answer_seconds"]


def test_skill_scenario_exact(store, seeder):
    record = seeder.seed("skill")
    ledger = report_result(store, "skill_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "skill_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])


def test_queue_skill_scenario_exact(store, seeder):
    record = seeder.seed("queue_skill")
    ledger = report_result(store, "queue_skill_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "queue_skill_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "queue_skill_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_minimum_level"] >= record["minimum_level"]
    assert profile["total_weight"] >= record["weight"]


def test_sla_policy_scenario_exact(store, seeder):
    record = seeder.seed("sla_policy")
    ledger = report_result(store, "sla_policy_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "sla_policy_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "sla_policy_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_answer_within_seconds"] >= record["answer_within_seconds"]
    assert profile["total_answer_pct"] >= record["answer_pct"]


def test_disposition_scenario_exact(store, seeder):
    record = seeder.seed("disposition")
    ledger = report_result(store, "disposition_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "disposition_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])


def test_wrapup_code_scenario_exact(store, seeder):
    record = seeder.seed("wrapup_code")
    ledger = report_result(store, "wrapup_code_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "wrapup_code_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "wrapup_code_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_max_seconds"] >= record["max_seconds"]
