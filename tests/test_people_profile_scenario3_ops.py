"""Profile CLI scenario exact tests for the people group."""

from __future__ import annotations

import pytest

from harness import assert_profile_cli_scenario

SCENARIO = [
    ("agent", "applicant", "AGT"),
    ("team", "forming", "TEA"),
    ("team_member", "active", "TMB"),
    ("agent_skill", "active", "ASK"),
    ("shift_pattern", "draft", "SHP"),
    ("roster_entry", "planned", "ROS"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_people_profile_cli_scenario_exact(db_path, capsys, monkeypatch, entity, initial, prefix):
    assert_profile_cli_scenario(db_path, capsys, monkeypatch, entity, initial, prefix)
