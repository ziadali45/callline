"""Profile scenario exact tests for the queues group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario, cli_empty_reports

SHORT = "short queues note"
MEDIUM = "medium queues note with enough detail to pass forty chars"
LONG = "long queues note " + "x" * 170

SCENARIO = [
    ("queue", "planned", "active", "QUE"),
    ("skill", "draft", "active", "SKL"),
    ("queue_skill", "active", "retired", "QSK"),
    ("sla_policy", "draft", "active", "SLA"),
    ("disposition", "active", "retired", "DSP"),
    ("wrapup_code", "active", "retired", "WRP"),
]


@pytest.mark.parametrize("entity,initial,next_status,prefix", SCENARIO)
def test_queues_profile_scenario_exact(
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
def test_queues_profile_scenario_cli_exact(db_path, capsys, entity, initial, next_status, prefix):
    cli_empty_reports(
        db_path,
        capsys,
        [
            (f"{entity}_notes_profile", ()),
            (f"{entity}_lifecycle_profile2", ()),
            (f"{entity}_freshness_profile", ("--as-of", "2026-01-15")),
        ],
    )
