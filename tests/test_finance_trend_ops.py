"""Monthly trend tests for the finance group."""

from __future__ import annotations

import pytest

from harness import assert_trend_exact, group_entities

ENTITIES = group_entities("finance")


@pytest.mark.parametrize("entity", ENTITIES)
def test_trend_exact(store, seeder, entity):
    assert_trend_exact(store, seeder, entity)
