"""Ageing audit tests for the interactions group."""

from __future__ import annotations

from harness import assert_ageing_bands, assert_ageing_empty, assert_ageing_future, group_entities

ENTITIES = group_entities("interactions")


def test_ageing_empty_quiet(store):
    assert_ageing_empty(store, ENTITIES)


def test_ageing_seeded_bands(store, seeder):
    assert_ageing_bands(store, seeder, ENTITIES)


def test_ageing_future_as_of_counts_older(store, seeder):
    assert_ageing_future(store, seeder, ENTITIES)
