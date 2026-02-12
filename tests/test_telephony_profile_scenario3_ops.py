"""Profile CLI scenario exact tests for the telephony group."""

from __future__ import annotations

import pytest

from harness import assert_profile_cli_scenario

SCENARIO = [
    ("trunk", "provisioning", "TRK"),
    ("extension", "available", "EXT"),
    ("ivr_flow", "draft", "IVR"),
    ("ivr_node", "active", "IVN"),
    ("recording", "stored", "REC"),
    ("retention_policy", "draft", "RTP"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_telephony_profile_cli_scenario_exact(
    db_path, capsys, monkeypatch, entity, initial, prefix
):
    assert_profile_cli_scenario(db_path, capsys, monkeypatch, entity, initial, prefix)
