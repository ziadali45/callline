"""Profile CLI scenario exact tests for the facilities group."""

from __future__ import annotations

import pytest

from harness import assert_profile_cli_scenario

SCENARIO = [
    ("site", "planned", "SIT"),
    ("workstation", "available", "WKS"),
    ("headset_asset", "in_stock", "HED"),
    ("software_license", "active", "LIC"),
    ("vendor", "prospect", "VEN"),
    ("purchase_order", "draft", "PUR"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_facilities_profile_cli_scenario_exact(
    db_path, capsys, monkeypatch, entity, initial, prefix
):
    assert_profile_cli_scenario(db_path, capsys, monkeypatch, entity, initial, prefix)
