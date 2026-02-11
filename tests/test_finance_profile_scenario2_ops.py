"""Second profile scenario exact tests for the finance group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario2

SCENARIO = [
    ("budget", "draft", "name", [], "period_start", "amount", []),
    ("expense_claim", "submitted", "agent", [], "incurred_on", "amount", [("agent", 1)]),
    ("payroll_run", "draft", "period_start", [], "period_start", "gross_total", []),
    ("timesheet", "open", "agent", [], "period_start", "regular_hours", [("agent", 1)]),
    ("bonus_award", "nominated", "agent", [], "awarded_on", "amount", [("agent", 1)]),
    ("referral", "submitted", "referrer", [], None, "bonus", [("referrer", 1)]),
]


@pytest.mark.parametrize("entity,initial,label,flags,dated,numeric,refs", SCENARIO)
def test_finance_profile_scenario2_exact(
    store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
):
    assert_profile_scenario2(
        store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
    )
