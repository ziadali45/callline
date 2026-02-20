"""Export/import profile scenario tests for the quality group."""

from __future__ import annotations

import pytest

from harness import assert_export_import_profile

SCENARIO = [
    ("qa_criterion", "draft", "QAC"),
    ("qa_evaluation", "draft", "QAE"),
    ("coaching_session", "scheduled", "COA"),
    ("training_course", "draft", "TRC"),
    ("training_enrollment", "enrolled", "TRE"),
    ("performance_review", "draft", "PRV"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_quality_export_import_profile_exact(
    store, seeder, monkeypatch, tmp_path, entity, initial, prefix
):
    assert_export_import_profile(store, seeder, monkeypatch, tmp_path, entity, initial, prefix)
