"""Control depth tests for the interactions group."""

from __future__ import annotations

import pytest

from callline.reports import REPORTS as REPORT_SPECS
from harness import (
    assert_control_note_clear,
    assert_control_scenario,
    assert_desk_registered,
    assert_reports_empty_quiet,
    cli_empty_reports,
    control_reports,
    group_entities,
)

ENTITIES = group_entities("interactions")
REPORTS = control_reports("interactions")
ACTIONS = [f"{entity}_control_note_clear" for entity in ENTITIES]


def test_control_registered(store):
    assert_desk_registered(REPORTS, ACTIONS, "interactions")
    assert len(REPORTS) == 36 and len(ACTIONS) == 6


def test_control_empty_quiet(store):
    assert_reports_empty_quiet(store, REPORTS, "2026-01-15")


def test_control_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            (name, ("--as-of", "2026-01-15") if "as_of" in REPORT_SPECS[name].params else ())
            for name in REPORTS
        ],
    )


@pytest.mark.parametrize("entity", ENTITIES)
def test_control_scenario(store, seeder, monkeypatch, entity):
    assert_control_scenario(store, seeder, monkeypatch, entity)


@pytest.mark.parametrize("entity", ENTITIES)
def test_control_note_clear(store, seeder, entity):
    assert_control_note_clear(store, seeder, entity)
