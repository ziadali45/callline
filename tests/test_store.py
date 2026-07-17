import os
import stat

import pytest

from callline.errors import CalllineError
from callline.registry import ENTITIES
from callline.store import SCHEMA_VERSION, Store


@pytest.fixture()
def store(tmp_path):
    opened = Store.open(tmp_path / "centre.db")
    yield opened
    opened.close()


def test_open_creates_all_tables(store):
    rows = store.conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    tables = {row["name"] for row in rows}
    assert set(ENTITIES) <= tables
    assert {"counters", "audit_log", "schema_meta"} <= tables
    assert store.schema_version() == SCHEMA_VERSION
    assert store.integrity_ok()


def test_database_file_is_0600(tmp_path):
    path = tmp_path / "centre.db"
    Store.open(path).close()
    if os.name == "posix":
        assert stat.S_IMODE(os.stat(path).st_mode) == 0o600


def test_missing_database_refused_without_create(tmp_path):
    with pytest.raises(CalllineError) as caught:
        Store.open(tmp_path / "nope.db", create=False)
    assert caught.value.code == "db_missing"


def test_parent_must_exist(tmp_path):
    with pytest.raises(CalllineError) as caught:
        Store.open(tmp_path / "gone" / "centre.db")
    assert caught.value.code == "db_unwritable"


def test_counter_codes_never_reuse(store):
    with store.write():
        assert store.next_code("CLI") == "CLI-0001"
        assert store.next_code("CLI") == "CLI-0002"
        assert store.next_code("AGT") == "AGT-0001"


def test_write_rolls_back_on_failure(store):
    with pytest.raises(RuntimeError), store.write():
        store.next_code("CLI")
        raise RuntimeError("boom")
    row = store.conn.execute("SELECT value FROM counters WHERE name='CLI'").fetchone()
    assert row is None


def test_nested_write_joins_outer(store):
    with store.write():
        with store.write():  # nested join is the behaviour under test
            store.next_code("CLI")
    row = store.conn.execute("SELECT value FROM counters WHERE name='CLI'").fetchone()
    assert row["value"] == 1


def test_audit_requires_actor(store):
    with store.write(), pytest.raises(CalllineError) as caught:
        store.audit("  ", "create", "client", 1)
    assert caught.value.code == "actor_required"
    with store.write():
        store.audit("ops.lead", "create", "client", 1, "CLI-0001")
    row = store.conn.execute("SELECT actor, action FROM audit_log").fetchone()
    assert (row["actor"], row["action"]) == ("ops.lead", "create")


def test_reopen_keeps_data(tmp_path):
    path = tmp_path / "centre.db"
    first = Store.open(path)
    with first.write():
        first.next_code("CLI")
    first.close()
    second = Store.open(path)
    with second.write():
        assert second.next_code("CLI") == "CLI-0002"
    second.close()
