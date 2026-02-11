"""Second profile scenario exact tests for the people group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario2

SCENARIO = [
    ("agent", "applicant", "name", [], "hired_on", None, [("site", 0)]),
    ("team", "forming", "name", [], None, "max_size", [("queue", 0)]),
    ("team_member", "active", "team", [], "joined_on", None, [("team", 1), ("agent", 1)]),
    ("agent_skill", "active", "agent", [], "certified_on", "level", [("agent", 1), ("skill", 1)]),
    ("shift_pattern", "draft", "name", [], None, "break_minutes", []),
    (
        "roster_entry",
        "planned",
        "agent",
        [],
        "work_date",
        None,
        [("agent", 1), ("pattern", 1), ("queue", 0)],
    ),
]


@pytest.mark.parametrize("entity,initial,label,flags,dated,numeric,refs", SCENARIO)
def test_people_profile_scenario2_exact(
    store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
):
    assert_profile_scenario2(
        store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
    )
