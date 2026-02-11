"""Second profile scenario exact tests for the queues group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario2

SCENARIO = [
    ("queue", "planned", "name", [], None, "priority", [("client", 1), ("overflow_queue", 0)]),
    ("skill", "draft", "name", ["certification_required"], None, None, []),
    ("queue_skill", "active", "queue", [], None, "minimum_level", [("queue", 1), ("skill", 1)]),
    ("sla_policy", "draft", "name", [], None, "answer_within_seconds", [("queue", 1)]),
    ("disposition", "active", "name", ["requires_callback", "counts_as_sale"], None, None, []),
    ("wrapup_code", "active", "name", [], None, "max_seconds", []),
]


@pytest.mark.parametrize("entity,initial,label,flags,dated,numeric,refs", SCENARIO)
def test_queues_profile_scenario2_exact(
    store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
):
    assert_profile_scenario2(
        store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
    )
