"""Profile scenario exact tests for the scheduling group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario, cli_empty_reports

SHORT = "short scheduling note"
MEDIUM = "medium scheduling note with enough detail to pass forty chars"
LONG = "long scheduling note " + "x" * 170

SCENARIO = [
    ("shift", "scheduled", "in_progress", "SHF"),
    ("shift_swap", "requested", "approved", "SWP"),
    ("absence", "reported", "verified", "ABS"),
    ("leave_request", "requested", "approved", "LEV"),
    ("overtime_request", "requested", "approved", "OVT"),
    ("holiday", "declared", "observed", "HOL"),
]


@pytest.mark.parametrize("entity,initial,next_status,prefix", SCENARIO)
def test_scheduling_profile_scenario_exact(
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
def test_scheduling_profile_scenario_cli_exact(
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
