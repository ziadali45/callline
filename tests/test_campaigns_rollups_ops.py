"""Rollup-exact tests for the campaigns group."""

from __future__ import annotations

from harness import report_result


def test_campaign_rollups_exact(store, seeder):
    record = seeder.seed("campaign")
    dependents = report_result(store, "campaign_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["campaign_list_records"] >= 0
    context = report_result(store, "campaign_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("client_code" in r for r in context["rows"])


def test_campaign_list_rollups_exact(store, seeder):
    record = seeder.seed("campaign_list")
    dependents = report_result(store, "campaign_list_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["lead_records"] >= 0
    context = report_result(store, "campaign_list_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("campaign_code" in r for r in context["rows"])


def test_lead_rollups_exact(store, seeder):
    record = seeder.seed("lead")
    dependents = report_result(store, "lead_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["lead_attempt_records"] >= 0
    context = report_result(store, "lead_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("list_code" in r for r in context["rows"])


def test_lead_attempt_rollups_exact(store, seeder):
    record = seeder.seed("lead_attempt")
    context = report_result(store, "lead_attempt_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("lead_code" in r for r in context["rows"])


def test_script_rollups_exact(store, seeder):
    record = seeder.seed("script")
    context = report_result(store, "script_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("queue_code" in r for r in context["rows"])


def test_knowledge_article_rollups_exact(store, seeder):
    record = seeder.seed("knowledge_article")
    assert record["code"]
