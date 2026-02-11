"""Profile CLI scenario exact tests for the finance group."""

from __future__ import annotations

import pytest

from harness import assert_profile_cli_scenario

SCENARIO = [
    ("budget", "draft", "BUD"),
    ("expense_claim", "submitted", "EXP"),
    ("payroll_run", "draft", "PAY"),
    ("timesheet", "open", "TIM"),
    ("bonus_award", "nominated", "BON"),
    ("referral", "submitted", "REF"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_finance_profile_cli_scenario_exact(db_path, capsys, monkeypatch, entity, initial, prefix):
    assert_profile_cli_scenario(db_path, capsys, monkeypatch, entity, initial, prefix)
