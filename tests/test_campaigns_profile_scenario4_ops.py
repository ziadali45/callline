"""Export/import profile scenario tests for the campaigns group."""

from __future__ import annotations

import pytest

from harness import assert_export_import_profile

SCENARIO = [
    ("campaign", "draft", "CMP"),
    ("campaign_list", "loading", "CML"),
    ("lead", "new", "LED"),
    ("lead_attempt", "recorded", "LAT"),
    ("script", "draft", "SCR"),
    ("knowledge_article", "draft", "KBA"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_campaigns_export_import_profile_exact(
    store, seeder, monkeypatch, tmp_path, entity, initial, prefix
):
    assert_export_import_profile(store, seeder, monkeypatch, tmp_path, entity, initial, prefix)
