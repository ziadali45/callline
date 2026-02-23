"""Profile scenario exact tests for the interactions group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario, cli_empty_reports

SHORT = "short interactions note"
MEDIUM = "medium interactions note with enough detail to pass forty chars"
LONG = "long interactions note " + "x" * 170

SCENARIO = [
    ("call", "queued", "ringing", "CAL"),
    ("interaction", "open", "pending", "INT"),
    ("callback", "scheduled", "due", "CBK"),
    ("ticket", "open", "assigned", "TCK"),
    ("escalation", "raised", "acknowledged", "ESC"),
    ("survey_response", "received", "reviewed", "SUR"),
]


@pytest.mark.parametrize("entity,initial,next_status,prefix", SCENARIO)
def test_interactions_profile_scenario_exact(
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
def test_interactions_profile_scenario_cli_exact(
    db_path, capsys, entity, initial, next_status, prefix
):
    cli_empty_reports(
        db_path,
        capsys,
        [
            (f"{entity}_notes_profile", ()),
            (f"{entity}_lifecycle_profile2", ()),
            (f"{entity}_freshness_profile", ("--as-of", "2026-01-15")),
        ],
    )
