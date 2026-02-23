"""Export/import profile scenario tests for the scheduling group."""

from __future__ import annotations

import pytest

from harness import assert_export_import_profile

SCENARIO = [
    ("shift", "scheduled", "SHF"),
    ("shift_swap", "requested", "SWP"),
    ("absence", "reported", "ABS"),
    ("leave_request", "requested", "LEV"),
    ("overtime_request", "requested", "OVT"),
    ("holiday", "declared", "HOL"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_scheduling_export_import_profile_exact(
    store, seeder, monkeypatch, tmp_path, entity, initial, prefix
):
    assert_export_import_profile(store, seeder, monkeypatch, tmp_path, entity, initial, prefix)
