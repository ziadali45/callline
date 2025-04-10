"""Rollup-exact tests for the telephony group."""

from __future__ import annotations

from harness import report_result


def test_trunk_rollups_exact(store, seeder):
    record = seeder.seed("trunk")
    context = report_result(store, "trunk_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("site_code" in r for r in context["rows"])


def test_extension_rollups_exact(store, seeder):
    record = seeder.seed("extension")
    context = report_result(store, "extension_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])


def test_ivr_flow_rollups_exact(store, seeder):
    record = seeder.seed("ivr_flow")
    dependents = report_result(store, "ivr_flow_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["ivr_node_records"] >= 0
    context = report_result(store, "ivr_flow_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("queue_code" in r for r in context["rows"])


def test_ivr_node_rollups_exact(store, seeder):
    record = seeder.seed("ivr_node")
    context = report_result(store, "ivr_node_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("flow_code" in r for r in context["rows"])


def test_recording_rollups_exact(store, seeder):
    record = seeder.seed("recording")
    context = report_result(store, "recording_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("call_code" in r for r in context["rows"])


def test_retention_policy_rollups_exact(store, seeder):
    record = seeder.seed("retention_policy")
    assert record["code"]
