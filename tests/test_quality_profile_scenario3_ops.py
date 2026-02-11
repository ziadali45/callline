"""Profile CLI scenario exact tests for the quality group."""

from __future__ import annotations

import pytest

from harness import assert_profile_cli_scenario

SCENARIO = [
    ("qa_criterion", "draft", "QAC"),
    ("qa_evaluation", "draft", "QAE"),
    ("coaching_session", "scheduled", "COA"),
    ("training_course", "draft", "TRC"),
    ("training_enrollment", "enrolled", "TRE"),
    ("performance_review", "draft", "PRV"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_quality_profile_cli_scenario_exact(db_path, capsys, monkeypatch, entity, initial, prefix):
    assert_profile_cli_scenario(db_path, capsys, monkeypatch, entity, initial, prefix)
