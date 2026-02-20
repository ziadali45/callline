"""Export/import profile scenario tests for the interactions group."""

from __future__ import annotations

import pytest

from harness import assert_export_import_profile

SCENARIO = [
    ("call", "queued", "CAL"),
    ("interaction", "open", "INT"),
    ("callback", "scheduled", "CBK"),
    ("ticket", "open", "TCK"),
    ("escalation", "raised", "ESC"),
    ("survey_response", "received", "SUR"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_interactions_export_import_profile_exact(
    store, seeder, monkeypatch, tmp_path, entity, initial, prefix
):
    assert_export_import_profile(store, seeder, monkeypatch, tmp_path, entity, initial, prefix)
