"""Second profile scenario exact tests for the scheduling group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario2

SCENARIO = [
    (
        "shift",
        "scheduled",
        "agent",
        [],
        "starts_at",
        "planned_break_minutes",
        [("agent", 1), ("queue", 1)],
    ),
    (
        "shift_swap",
        "requested",
        "shift",
        [],
        None,
        None,
        [("shift", 1), ("requester", 1), ("cover", 1)],
    ),
    ("absence", "reported", "agent", [], "absence_date", None, [("agent", 1)]),
    ("leave_request", "requested", "agent", [], "starts_on", "days", [("agent", 1)]),
    ("overtime_request", "requested", "agent", [], "work_date", "hours", [("agent", 1)]),
    ("holiday", "declared", "name", ["paid"], "holiday_date", None, [("site", 0)]),
]


@pytest.mark.parametrize("entity,initial,label,flags,dated,numeric,refs", SCENARIO)
def test_scheduling_profile_scenario2_exact(
    store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
):
    assert_profile_scenario2(
        store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
    )
