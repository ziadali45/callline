"""Profile scenario exact tests for the people group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario, cli_empty_reports

SHORT = "short people note"
MEDIUM = "medium people note with enough detail to pass forty chars"
LONG = "long people note " + "x" * 170

SCENARIO = [
    ("agent", "applicant", "training", "AGT"),
    ("team", "forming", "active", "TEA"),
    ("team_member", "active", "left", "TMB"),
    ("agent_skill", "active", "expired", "ASK"),
    ("shift_pattern", "draft", "active", "SHP"),
    ("roster_entry", "planned", "published", "ROS"),
]


@pytest.mark.parametrize("entity,initial,next_status,prefix", SCENARIO)
def test_people_profile_scenario_exact(
    store, seeder, monkeypatch, entity, initial, next_status, prefix
):
    assert_profile_scenario(
        store,
        seeder,
        monkeypatch,
        entity,
        initial,
        next_status,
        prefix,
        (SHORT, MEDIUM, LONG),
    )


@pytest.mark.parametrize("entity,initial,next_status,prefix", SCENARIO)
def test_people_profile_scenario_cli_exact(db_path, capsys, entity, initial, next_status, prefix):
    cli_empty_reports(
        db_path,
        capsys,
        [
            (f"{entity}_notes_profile", ()),
            (f"{entity}_lifecycle_profile2", ()),
            (f"{entity}_freshness_profile", ("--as-of", "2026-01-15")),
        ],
    )
