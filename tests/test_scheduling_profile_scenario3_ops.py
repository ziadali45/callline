"""Profile CLI scenario exact tests for the scheduling group."""

from __future__ import annotations

import pytest

from harness import assert_profile_cli_scenario

SCENARIO = [
    ("shift", "scheduled", "SHF"),
    ("shift_swap", "requested", "SWP"),
    ("absence", "reported", "ABS"),
    ("leave_request", "requested", "LEV"),
    ("overtime_request", "requested", "OVT"),
    ("holiday", "declared", "HOL"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_scheduling_profile_cli_scenario_exact(
    db_path, capsys, monkeypatch, entity, initial, prefix
):
    assert_profile_cli_scenario(db_path, capsys, monkeypatch, entity, initial, prefix)
