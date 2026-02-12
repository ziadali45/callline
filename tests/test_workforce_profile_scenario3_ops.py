"""Profile CLI scenario exact tests for the workforce group."""

from __future__ import annotations

import pytest

from harness import assert_profile_cli_scenario

SCENARIO = [
    ("forecast", "draft", "FOR"),
    ("staffing_plan", "draft", "STF"),
    ("adherence_event", "recorded", "ADH"),
    ("aux_code", "active", "AUX"),
    ("break_entry", "open", "BRK"),
    ("service_snapshot", "captured", "SNP"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_workforce_profile_cli_scenario_exact(
    db_path, capsys, monkeypatch, entity, initial, prefix
):
    assert_profile_cli_scenario(db_path, capsys, monkeypatch, entity, initial, prefix)
