"""Assurance depth tests for the interactions group."""

from __future__ import annotations

import pytest

from harness import (
    assert_assurance_note,
    assert_assurance_scenario,
    assert_desk_registered,
    assert_reports_empty_quiet,
    assurance_reports,
    cli_empty_reports,
    group_entities,
)

ENTITIES = group_entities("interactions")
REPORTS = assurance_reports("interactions")
ACTIONS = [f"{entity}_assurance_note" for entity in ENTITIES]


def test_assurance_registered(store):
    assert_desk_registered(REPORTS, ACTIONS, "interactions")
    assert len(REPORTS) == 24 and len(ACTIONS) == 6


def test_assurance_empty_quiet(store):
    assert_reports_empty_quiet(store, REPORTS, "2026-01-15")


def test_assurance_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [(name, ("--as-of", "2026-01-15") if "timestamp" in name else ()) for name in REPORTS],
    )


@pytest.mark.parametrize("entity", ENTITIES)
def test_assurance_scenario(store, seeder, monkeypatch, entity):
    assert_assurance_scenario(store, seeder, monkeypatch, entity)


@pytest.mark.parametrize("entity", ENTITIES)
def test_assurance_note(store, seeder, entity):
    assert_assurance_note(store, seeder, entity)
