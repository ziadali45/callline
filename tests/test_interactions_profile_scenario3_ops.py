"""Profile CLI scenario exact tests for the interactions group."""

from __future__ import annotations

import pytest

from harness import assert_profile_cli_scenario

SCENARIO = [
    ("call", "queued", "CAL"),
    ("interaction", "open", "INT"),
    ("callback", "scheduled", "CBK"),
    ("ticket", "open", "TCK"),
    ("escalation", "raised", "ESC"),
    ("survey_response", "received", "SUR"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_interactions_profile_cli_scenario_exact(
    db_path, capsys, monkeypatch, entity, initial, prefix
):
    assert_profile_cli_scenario(db_path, capsys, monkeypatch, entity, initial, prefix)
