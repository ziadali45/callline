"""Profile CLI scenario exact tests for the queues group."""

from __future__ import annotations

import pytest

from harness import assert_profile_cli_scenario

SCENARIO = [
    ("queue", "planned", "QUE"),
    ("skill", "draft", "SKL"),
    ("queue_skill", "active", "QSK"),
    ("sla_policy", "draft", "SLA"),
    ("disposition", "active", "DSP"),
    ("wrapup_code", "active", "WRP"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_queues_profile_cli_scenario_exact(db_path, capsys, monkeypatch, entity, initial, prefix):
    assert_profile_cli_scenario(db_path, capsys, monkeypatch, entity, initial, prefix)
