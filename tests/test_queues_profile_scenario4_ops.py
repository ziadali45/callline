"""Export/import profile scenario tests for the queues group."""

from __future__ import annotations

import pytest

from harness import assert_export_import_profile

SCENARIO = [
    ("queue", "planned", "QUE"),
    ("skill", "draft", "SKL"),
    ("queue_skill", "active", "QSK"),
    ("sla_policy", "draft", "SLA"),
    ("disposition", "active", "DSP"),
    ("wrapup_code", "active", "WRP"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_queues_export_import_profile_exact(
    store, seeder, monkeypatch, tmp_path, entity, initial, prefix
):
    assert_export_import_profile(store, seeder, monkeypatch, tmp_path, entity, initial, prefix)
