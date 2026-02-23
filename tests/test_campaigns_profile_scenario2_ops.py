"""Second profile scenario exact tests for the campaigns group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario2

SCENARIO = [
    ("campaign", "draft", "name", [], "starts_on", "budget", [("client", 1)]),
    ("campaign_list", "loading", "name", [], "loaded_on", "record_count", [("campaign", 1)]),
    ("lead", "new", "name", [], "last_attempt_at", "priority", [("list", 1)]),
    ("lead_attempt", "recorded", "lead", [], "attempted_at", None, [("lead", 1), ("agent", 1)]),
    ("script", "draft", "name", [], None, "version", [("queue", 0)]),
    ("knowledge_article", "draft", "title", [], "review_due_on", None, []),
]


@pytest.mark.parametrize("entity,initial,label,flags,dated,numeric,refs", SCENARIO)
def test_campaigns_profile_scenario2_exact(
    store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
):
    assert_profile_scenario2(
        store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
    )
