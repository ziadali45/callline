"""Profile scenario exact tests for the facilities group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario, cli_empty_reports

SHORT = "short facilities note"
MEDIUM = "medium facilities note with enough detail to pass forty chars"
LONG = "long facilities note " + "x" * 170

SCENARIO = [
    ("site", "planned", "active", "SIT"),
    ("workstation", "available", "assigned", "WKS"),
    ("headset_asset", "in_stock", "issued", "HED"),
    ("software_license", "active", "expiring", "LIC"),
    ("vendor", "prospect", "active", "VEN"),
    ("purchase_order", "draft", "approved", "PUR"),
]


@pytest.mark.parametrize("entity,initial,next_status,prefix", SCENARIO)
def test_facilities_profile_scenario_exact(
    store, seeder, monkeypatch, entity, initial, next_status, prefix
):
    assert_profile_scenario(
        store,
        seeder,
        monkeypatch,
        entity,
        initial,
        next_status,
        prefix,
        (SHORT, MEDIUM, LONG),
    )


@pytest.mark.parametrize("entity,initial,next_status,prefix", SCENARIO)
def test_facilities_profile_scenario_cli_exact(
    db_path, capsys, entity, initial, next_status, prefix
):
    cli_empty_reports(
        db_path,
        capsys,
        [
            (f"{entity}_notes_profile", ()),
            (f"{entity}_lifecycle_profile2", ()),
            (f"{entity}_freshness_profile", ("--as-of", "2026-01-15")),
        ],
    )
