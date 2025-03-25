"""Scenario-exact audit tests for the people group."""

from __future__ import annotations

from harness import report_result


def test_agent_scenario_exact(store, seeder):
    record = seeder.seed("agent")
    ledger = report_result(store, "agent_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "agent_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])


def test_team_scenario_exact(store, seeder):
    record = seeder.seed("team")
    ledger = report_result(store, "team_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "team_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "team_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_max_size"] >= record["max_size"]


def test_team_member_scenario_exact(store, seeder):
    record = seeder.seed("team_member")
    ledger = report_result(store, "team_member_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "team_member_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])


def test_agent_skill_scenario_exact(store, seeder):
    record = seeder.seed("agent_skill")
    ledger = report_result(store, "agent_skill_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "agent_skill_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "agent_skill_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_level"] >= record["level"]


def test_shift_pattern_scenario_exact(store, seeder):
    record = seeder.seed("shift_pattern")
    ledger = report_result(store, "shift_pattern_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "shift_pattern_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
    numeric = report_result(store, "shift_pattern_numeric_profile_audit")
    profile = next(r for r in numeric["rows"] if r["status"] == record["status"])
    assert profile["total_break_minutes"] >= record["break_minutes"]


def test_roster_entry_scenario_exact(store, seeder):
    record = seeder.seed("roster_entry")
    ledger = report_result(store, "roster_entry_status_ledger_audit")
    assert sum(r["records"] for r in ledger["rows"]) >= 1
    assert sum(r["share_bp"] for r in ledger["rows"]) >= 9990
    ageing = report_result(store, "roster_entry_ageing_audit", as_of="2026-01-15")
    assert sum(r["records"] for r in ageing["rows"]) == sum(r["records"] for r in ledger["rows"])
