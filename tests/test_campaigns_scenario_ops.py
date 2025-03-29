"""Scenario-exact audit tests for the campaigns group."""

from __future__ import annotations

from harness import report_result


def test_campaign_scenario_exact(store, seeder):
    record = seeder.seed("campaign")
    ledger = report_result(store, "campaign_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "campaign_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "campaign_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_budget"] >= (record["budget"] or 0)
    assert profile["total_target_conversions"] >= (record["target_conversions"] or 0)


def test_campaign_list_scenario_exact(store, seeder):
    record = seeder.seed("campaign_list")
    ledger = report_result(store, "campaign_list_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "campaign_list_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "campaign_list_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_record_count"] >= (record["record_count"] or 0)


def test_lead_scenario_exact(store, seeder):
    record = seeder.seed("lead")
    ledger = report_result(store, "lead_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "lead_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "lead_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_priority"] >= (record["priority"] or 0)
    assert profile["total_attempts"] >= (record["attempts"] or 0)


def test_lead_attempt_scenario_exact(store, seeder):
    record = seeder.seed("lead_attempt")
    ledger = report_result(store, "lead_attempt_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "lead_attempt_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])


def test_script_scenario_exact(store, seeder):
    record = seeder.seed("script")
    ledger = report_result(store, "script_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "script_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "script_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_version"] >= (record["version"] or 0)


def test_knowledge_article_scenario_exact(store, seeder):
    record = seeder.seed("knowledge_article")
    ledger = report_result(store, "knowledge_article_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "knowledge_article_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
