"""Export/import profile scenario tests for the scheduling group."""

from __future__ import annotations

import pytest

from callline import records, transfer
from callline.store import Store
from harness import ACTOR, pin_clock, report_result

PINNED = "2026-01-15T10:00:00+00:00"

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
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity, notes="export scenario note")
    assert record["code"] == f"{prefix}-0001"
    assert record["status"] == initial
    payload = transfer.enrich_ref_codes(store, transfer.export_data(store))
    assert payload["format"] == "callline-export"
    exported = payload["entities"][entity]
    assert [row["code"] for row in exported] == [record["code"]]
    path = tmp_path / f"{entity}-export.json"
    transfer.write_json_file(path, payload)
    other = Store.open(tmp_path / f"{entity}-other.db")
    try:
        summary = transfer.import_data(other, transfer.read_json_file(path), ACTOR)
        assert summary["failures"] == []
        assert summary["created"] >= 1
        rows, total = records.list_records(other, entity)
        assert total == 1
        assert rows[0]["code"] == record["code"]
        assert rows[0]["status"] == initial
        assert rows[0]["notes"] == "export scenario note"
        notes = report_result(other, f"{entity}_notes_profile")
        assert notes["rows"][0]["records"] == 1
        assert notes["rows"][0]["short_notes"] == 1
        assert notes["rows"][0]["note_chars"] == 20
        lifecycle = report_result(other, f"{entity}_lifecycle_profile2")
        assert lifecycle["rows"][0]["share_bp"] == 10000
        assert lifecycle["rows"][0]["codes"] == 1
        again = transfer.import_data(other, transfer.read_json_file(path), ACTOR)
        assert again["created"] == 0
        assert len(again["failures"]) == summary["created"]
        backup = tmp_path / f"{entity}-backup.db"
        transfer.backup(other, backup)
        seeder.seed(entity)
        transfer.restore(other, backup)
        rows, total = records.list_records(other, entity)
        assert total == 1
        assert rows[0]["code"] == record["code"]
    finally:
        other.close()
