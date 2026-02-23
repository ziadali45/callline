"""Profile scenario exact tests for the finance group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario, cli_empty_reports

SHORT = "short finance note"
MEDIUM = "medium finance note with enough detail to pass forty chars"
LONG = "long finance note " + "x" * 170

SCENARIO = [
    ("budget", "draft", "approved", "BUD"),
    ("expense_claim", "submitted", "approved", "EXP"),
    ("payroll_run", "draft", "calculated", "PAY"),
    ("timesheet", "open", "submitted", "TIM"),
    ("bonus_award", "nominated", "approved", "BON"),
    ("referral", "submitted", "screening", "REF"),
]


@pytest.mark.parametrize("entity,initial,next_status,prefix", SCENARIO)
def test_finance_profile_scenario_exact(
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
def test_finance_profile_scenario_cli_exact(db_path, capsys, entity, initial, next_status, prefix):
    cli_empty_reports(
        db_path,
        capsys,
        [
            (f"{entity}_notes_profile", ()),
            (f"{entity}_lifecycle_profile2", ()),
            (f"{entity}_freshness_profile", ("--as-of", "2026-01-15")),
        ],
    )
