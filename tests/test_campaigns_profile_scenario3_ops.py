"""Profile CLI scenario exact tests for the campaigns group."""

from __future__ import annotations

import pytest

from harness import assert_profile_cli_scenario

SCENARIO = [
    ("campaign", "draft", "CMP"),
    ("campaign_list", "loading", "CML"),
    ("lead", "new", "LED"),
    ("lead_attempt", "recorded", "LAT"),
    ("script", "draft", "SCR"),
    ("knowledge_article", "draft", "KBA"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_campaigns_profile_cli_scenario_exact(
    db_path, capsys, monkeypatch, entity, initial, prefix
):
    assert_profile_cli_scenario(db_path, capsys, monkeypatch, entity, initial, prefix)
