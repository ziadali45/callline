"""Second profile scenario exact tests for the quality group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario2

SCENARIO = [
    ("qa_criterion", "draft", "name", ["critical"], None, "weight", []),
    (
        "qa_evaluation",
        "draft",
        "agent",
        [],
        "evaluated_at",
        "score",
        [("agent", 1), ("evaluator", 1), ("call", 0)],
    ),
    (
        "coaching_session",
        "scheduled",
        "agent",
        [],
        "scheduled_at",
        None,
        [("agent", 1), ("coach", 1)],
    ),
    ("training_course", "draft", "name", [], None, "duration_hours", [("skill", 0)]),
    (
        "training_enrollment",
        "enrolled",
        "course",
        [],
        "enrolled_on",
        "score",
        [("course", 1), ("agent", 1)],
    ),
    (
        "performance_review",
        "draft",
        "agent",
        [],
        "period_start",
        "rating",
        [("agent", 1), ("reviewer", 1)],
    ),
]


@pytest.mark.parametrize("entity,initial,label,flags,dated,numeric,refs", SCENARIO)
def test_quality_profile_scenario2_exact(
    store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
):
    assert_profile_scenario2(
        store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
    )
