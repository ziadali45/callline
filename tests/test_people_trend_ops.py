"""Monthly trend tests for the people group."""

from __future__ import annotations

from harness import group_entities, report_result


def test_agent_trend_exact(store, seeder):
    record = seeder.seed("agent")
    result = report_result(store, "agent_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_team_trend_exact(store, seeder):
    record = seeder.seed("team")
    result = report_result(store, "team_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_team_member_trend_exact(store, seeder):
    record = seeder.seed("team_member")
    result = report_result(store, "team_member_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_agent_skill_trend_exact(store, seeder):
    record = seeder.seed("agent_skill")
    result = report_result(store, "agent_skill_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_shift_pattern_trend_exact(store, seeder):
    record = seeder.seed("shift_pattern")
    result = report_result(store, "shift_pattern_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_roster_entry_trend_exact(store, seeder):
    record = seeder.seed("roster_entry")
    result = report_result(store, "roster_entry_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]
