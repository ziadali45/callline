"""Profile scenario exact tests for the quality group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario, cli_empty_reports

SHORT = "short quality note"
MEDIUM = "medium quality note with enough detail to pass forty chars"
LONG = "long quality note " + "x" * 170

SCENARIO = [
    ("qa_criterion", "draft", "active", "QAC"),
    ("qa_evaluation", "draft", "submitted", "QAE"),
    ("coaching_session", "scheduled", "completed", "COA"),
    ("training_course", "draft", "open", "TRC"),
    ("training_enrollment", "enrolled", "attending", "TRE"),
    ("performance_review", "draft", "shared", "PRV"),
]


@pytest.mark.parametrize("entity,initial,next_status,prefix", SCENARIO)
def test_quality_profile_scenario_exact(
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
def test_quality_profile_scenario_cli_exact(db_path, capsys, entity, initial, next_status, prefix):
    cli_empty_reports(
        db_path,
        capsys,
        [
            (f"{entity}_notes_profile", ()),
            (f"{entity}_lifecycle_profile2", ()),
            (f"{entity}_freshness_profile", ("--as-of", "2026-01-15")),
        ],
    )
