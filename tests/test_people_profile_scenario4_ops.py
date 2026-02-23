"""Export/import profile scenario tests for the people group."""

from __future__ import annotations

import pytest

from harness import assert_export_import_profile

SCENARIO = [
    ("agent", "applicant", "AGT"),
    ("team", "forming", "TEA"),
    ("team_member", "active", "TMB"),
    ("agent_skill", "active", "ASK"),
    ("shift_pattern", "draft", "SHP"),
    ("roster_entry", "planned", "ROS"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_people_export_import_profile_exact(
    store, seeder, monkeypatch, tmp_path, entity, initial, prefix
):
    assert_export_import_profile(store, seeder, monkeypatch, tmp_path, entity, initial, prefix)
