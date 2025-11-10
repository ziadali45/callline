"""Profile scenario exact tests for the workforce group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario, cli_empty_reports

SHORT = "short workforce note"
MEDIUM = "medium workforce note with enough detail to pass forty chars"
LONG = "long workforce note " + "x" * 170

SCENARIO = [
    ("forecast", "draft", "published", "FOR"),
    ("staffing_plan", "draft", "approved", "STF"),
    ("adherence_event", "recorded", "excused", "ADH"),
    ("aux_code", "active", "retired", "AUX"),
    ("break_entry", "open", "closed", "BRK"),
    ("service_snapshot", "captured", "reviewed", "SNP"),
]


@pytest.mark.parametrize("entity,initial,next_status,prefix", SCENARIO)
def test_workforce_profile_scenario_exact(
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
def test_workforce_profile_scenario_cli_exact(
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
