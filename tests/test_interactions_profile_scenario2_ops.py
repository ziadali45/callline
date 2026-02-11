"""Second profile scenario exact tests for the interactions group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario2

SCENARIO = [
    (
        "call",
        "queued",
        "queue",
        [],
        "started_at",
        "wait_seconds",
        [("queue", 1), ("agent", 0), ("disposition", 0)],
    ),
    (
        "interaction",
        "open",
        "queue",
        ["resolved"],
        "started_at",
        "first_response_seconds",
        [("queue", 1), ("agent", 0)],
    ),
    ("callback", "scheduled", "queue", [], "due_at", "attempts", [("queue", 1), ("agent", 0)]),
    ("ticket", "open", "queue", [], "opened_at", None, [("queue", 1), ("agent", 0)]),
    ("escalation", "raised", "ticket", [], "raised_at", "level", [("ticket", 1), ("raised_by", 1)]),
    (
        "survey_response",
        "received",
        "call",
        [],
        "received_at",
        "score",
        [("call", 0), ("agent", 1)],
    ),
]


@pytest.mark.parametrize("entity,initial,label,flags,dated,numeric,refs", SCENARIO)
def test_interactions_profile_scenario2_exact(
    store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
):
    assert_profile_scenario2(
        store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
    )
