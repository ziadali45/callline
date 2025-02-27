"""Dependent rollups and second-edge guards for the campaigns group."""

from __future__ import annotations

import pytest

from harness import act, refused, report_result

REPORTS = [
    "campaign_dependents_audit",
    "campaign_parent_context_audit",
    "campaign_list_dependents_audit",
    "campaign_list_parent_context_audit",
    "lead_dependents_audit",
    "lead_parent_context_audit",
    "lead_attempt_parent_context_audit",
    "script_parent_context_audit",
]
ENTITIES = ["campaign", "campaign_list", "lead", "lead_attempt", "script", "knowledge_article"]
ACTIONS = [
    ("campaign_audit_active_guard", "campaign", "draft", "active"),
    ("campaign_list_audit_ready_guard", "campaign_list", "loading", "ready"),
    ("lead_audit_queued_guard", "lead", "new", "queued"),
    ("script_audit_approved_guard", "script", "draft", "approved"),
    ("knowledge_article_audit_published_guard", "knowledge_article", "draft", "published"),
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


def test_campaign_dependents_exact(store, seeder):
    record = seeder.seed("campaign")
    ledger = report_result(store, "campaign_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_campaign_list_dependents_exact(store, seeder):
    record = seeder.seed("campaign_list")
    ledger = report_result(store, "campaign_list_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_lead_dependents_exact(store, seeder):
    record = seeder.seed("lead")
    ledger = report_result(store, "lead_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_lead_attempt_dependents_exact(store, seeder):
    record = seeder.seed("lead_attempt")
    ledger = report_result(store, "lead_attempt_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_script_dependents_exact(store, seeder):
    record = seeder.seed("script")
    ledger = report_result(store, "script_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def test_knowledge_article_dependents_exact(store, seeder):
    record = seeder.seed("knowledge_article")
    ledger = report_result(store, "knowledge_article_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]
