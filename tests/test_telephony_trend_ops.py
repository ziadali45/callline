"""Monthly trend tests for the telephony group."""

from __future__ import annotations

from harness import group_entities, report_result


def test_trunk_trend_exact(store, seeder):
    record = seeder.seed("trunk")
    result = report_result(store, "trunk_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_extension_trend_exact(store, seeder):
    record = seeder.seed("extension")
    result = report_result(store, "extension_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_ivr_flow_trend_exact(store, seeder):
    record = seeder.seed("ivr_flow")
    result = report_result(store, "ivr_flow_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_ivr_node_trend_exact(store, seeder):
    record = seeder.seed("ivr_node")
    result = report_result(store, "ivr_node_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_recording_trend_exact(store, seeder):
    record = seeder.seed("recording")
    result = report_result(store, "recording_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_retention_policy_trend_exact(store, seeder):
    record = seeder.seed("retention_policy")
    result = report_result(store, "retention_policy_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]
