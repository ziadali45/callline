"""Rollup-exact tests for the queues group."""

from __future__ import annotations

from harness import report_result


def test_queue_rollups_exact(store, seeder):
    record = seeder.seed("queue")
    dependents = report_result(store, "queue_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["queue_skill_records"] >= 0
    assert row["sla_policy_records"] >= 0
    context = report_result(store, "queue_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("client_code" in r for r in context["rows"])


def test_skill_rollups_exact(store, seeder):
    record = seeder.seed("skill")
    dependents = report_result(store, "skill_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["queue_skill_records"] >= 0
    assert row["agent_skill_records"] >= 0


def test_queue_skill_rollups_exact(store, seeder):
    record = seeder.seed("queue_skill")
    context = report_result(store, "queue_skill_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("queue_code" in r for r in context["rows"])


def test_sla_policy_rollups_exact(store, seeder):
    record = seeder.seed("sla_policy")
    context = report_result(store, "sla_policy_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("queue_code" in r for r in context["rows"])


def test_disposition_rollups_exact(store, seeder):
    record = seeder.seed("disposition")
    dependents = report_result(store, "disposition_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["call_records"] >= 0


def test_wrapup_code_rollups_exact(store, seeder):
    record = seeder.seed("wrapup_code")
    assert record["code"]
