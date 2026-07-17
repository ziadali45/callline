import os
import stat

import pytest

from callline import records, transfer
from callline.errors import CalllineError
from callline.store import Store
from harness import ACTOR


def test_export_import_round_trip(store, seeder, tmp_path):
    client = seeder.seed("client")
    seeder.seed("queue", client=client["id"])
    payload = transfer.enrich_ref_codes(store, transfer.export_data(store))
    path = tmp_path / "export.json"
    transfer.write_json_file(path, payload)
    if os.name == "posix":
        assert stat.S_IMODE(os.stat(path).st_mode) == 0o600
    other = Store.open(tmp_path / "other.db")
    try:
        summary = transfer.import_data(other, transfer.read_json_file(path), ACTOR)
        assert summary["failures"] == []
        assert summary["created"] == 2
        rows, total = records.list_records(other, "client")
        assert total == 1
        assert rows[0]["code"] == client["code"]
        queues, _ = records.list_records(other, "queue")
        assert queues[0]["client"] == rows[0]["id"]
    finally:
        other.close()


def test_import_unknown_entity_row_failure(store):
    payload = {"format": "callline-export", "version": 1, "entities": {"nope": [{"code": "X-1"}]}}
    summary = transfer.import_data(store, payload, ACTOR)
    assert summary["created"] == 0
    assert summary["failures"][0]["error"] == "unknown_entity"


def test_read_bad_format_refused(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{}")
    with pytest.raises(CalllineError) as caught:
        transfer.read_json_file(path)
    assert caught.value.code == "bad_export"


def test_read_missing_file_refused(tmp_path):
    with pytest.raises(CalllineError) as caught:
        transfer.read_json_file(tmp_path / "missing.json")
    assert caught.value.code == "import_unreadable"


def test_backup_restore_reopens(store, seeder, tmp_path):
    client = seeder.seed("client")
    backup = tmp_path / "backup.db"
    transfer.backup(store, backup)
    if os.name == "posix":
        assert stat.S_IMODE(os.stat(backup).st_mode) == 0o600
    seeder.seed("client")
    transfer.restore(store, backup)
    rows, total = records.list_records(store, "client")
    assert total == 1
    assert rows[0]["code"] == client["code"]


def test_restore_replace_failure_keeps_store_usable(store, seeder, tmp_path, monkeypatch):
    client = seeder.seed("client")
    backup = tmp_path / "backup.db"
    transfer.backup(store, backup)

    def fail_replace(src, dst):
        raise OSError("replace blocked")

    monkeypatch.setattr(transfer.os, "replace", fail_replace)
    with pytest.raises(CalllineError) as caught:
        transfer.restore(store, backup)
    assert caught.value.code == "restore_unwritable"
    assert records.get_record(store, "client", client["code"])["code"] == client["code"]


def test_restore_corrupt_refused(store, tmp_path):
    path = tmp_path / "corrupt.db"
    path.write_bytes(b"not a database")
    with pytest.raises(CalllineError):
        transfer.restore(store, path)


def test_restore_empty_refused_and_live_data_kept(store, seeder, tmp_path):
    client = seeder.seed("client")
    empty = tmp_path / "empty.db"
    empty.write_bytes(b"")
    with pytest.raises(CalllineError) as caught:
        transfer.restore(store, empty)
    assert caught.value.code == "backup_corrupt"
    assert records.get_record(store, "client", client["code"])["code"] == client["code"]


def test_import_bad_rows_reported_not_dropped(store):
    payload = {
        "format": "callline-export",
        "version": 1,
        "entities": {"client": [42, {"code": [], "name": "x"}, {"code": "CLI-9", "bogus": 1}]},
    }
    summary = transfer.import_data(store, payload, ACTOR)
    assert summary["created"] == 0
    assert [f["error"] for f in summary["failures"]] == ["bad_row", "bad_code", "unknown_field"]
