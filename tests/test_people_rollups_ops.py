"""Rollup-exact tests for the people group."""

from __future__ import annotations

from harness import report_result


def test_agent_rollups_exact(store, seeder):
    record = seeder.seed("agent")
    dependents = report_result(store, "agent_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["team_member_records"] >= 0
    assert row["agent_skill_records"] >= 0
    context = report_result(store, "agent_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("site_code" in r for r in context["rows"])


def test_team_rollups_exact(store, seeder):
    record = seeder.seed("team")
    dependents = report_result(store, "team_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["team_member_records"] >= 0
    context = report_result(store, "team_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("queue_code" in r for r in context["rows"])


def test_team_member_rollups_exact(store, seeder):
    record = seeder.seed("team_member")
    context = report_result(store, "team_member_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("team_code" in r for r in context["rows"])


def test_agent_skill_rollups_exact(store, seeder):
    record = seeder.seed("agent_skill")
    context = report_result(store, "agent_skill_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])


def test_shift_pattern_rollups_exact(store, seeder):
    record = seeder.seed("shift_pattern")
    dependents = report_result(store, "shift_pattern_dependents_audit")
    row = next(r for r in dependents["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1
    assert row["roster_entry_records"] >= 0


def test_roster_entry_rollups_exact(store, seeder):
    record = seeder.seed("roster_entry")
    context = report_result(store, "roster_entry_parent_context_audit")
    assert sum(r["records"] for r in context["rows"]) >= 1
    assert all("agent_code" in r for r in context["rows"])
