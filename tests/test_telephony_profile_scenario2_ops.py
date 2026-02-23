"""Second profile scenario exact tests for the telephony group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario2

SCENARIO = [
    ("trunk", "provisioning", "name", [], None, "channels", [("site", 0)]),
    ("extension", "available", "number", [], None, None, [("agent", 1), ("queue", 0), ("site", 0)]),
    ("ivr_flow", "draft", "name", [], None, "version", [("queue", 1)]),
    ("ivr_node", "active", "name", [], None, None, [("flow", 1)]),
    ("recording", "stored", "call", ["consent"], "recorded_at", "duration_seconds", [("call", 1)]),
    ("retention_policy", "draft", "name", [], None, "retain_days", []),
]


@pytest.mark.parametrize("entity,initial,label,flags,dated,numeric,refs", SCENARIO)
def test_telephony_profile_scenario2_exact(
    store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
):
    assert_profile_scenario2(
        store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
    )
