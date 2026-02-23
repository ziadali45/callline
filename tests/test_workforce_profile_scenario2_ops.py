"""Second profile scenario exact tests for the workforce group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario2

SCENARIO = [
    ("forecast", "draft", "queue", [], "forecast_date", "expected_contacts", [("queue", 1)]),
    ("staffing_plan", "draft", "queue", [], "plan_date", "required_agents", [("queue", 1)]),
    (
        "adherence_event",
        "recorded",
        "agent",
        [],
        "occurred_at",
        "minutes",
        [("agent", 1), ("shift", 0)],
    ),
    ("aux_code", "active", "name", ["paid"], None, "max_minutes", []),
    ("break_entry", "open", "agent", [], "started_at", "minutes", [("agent", 1), ("aux_code", 1)]),
    ("service_snapshot", "captured", "queue", [], "captured_at", "offered", [("queue", 1)]),
]


@pytest.mark.parametrize("entity,initial,label,flags,dated,numeric,refs", SCENARIO)
def test_workforce_profile_scenario2_exact(
    store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
):
    assert_profile_scenario2(
        store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
    )
