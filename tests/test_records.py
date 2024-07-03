import pytest

from callline import records
from callline.errors import CalllineError
from harness import ACTOR


def test_update_and_audit(store, seeder):
    client = seeder.seed("client")
    updated = records.update_record(store, "client", client["code"], {"industry": "finance"}, ACTOR)
    assert updated["industry"] == "finance"
    rows = store.conn.execute(
        "SELECT action, actor FROM audit_log WHERE entity = 'client' ORDER BY id"
    ).fetchall()
    assert [r["action"] for r in rows] == ["create", "update"]
    assert all(r["actor"] == ACTOR for r in rows)


def test_update_unknown_field_refused(store, seeder):
    client = seeder.seed("client")
    with pytest.raises(CalllineError) as caught:
        records.update_record(store, "client", client["code"], {"nope": 1}, ACTOR)
    assert caught.value.code == "unknown_field"


def test_delete_unreferenced(store, seeder):
    client = seeder.seed("client")
    records.delete_record(store, "client", client["code"], ACTOR)
    with pytest.raises(CalllineError) as caught:
        records.get_record(store, "client", client["code"])
    assert caught.value.code == "not_found"


def test_delete_referenced_refused(store, seeder):
    client = seeder.seed("client")
    seeder.seed("queue", client=client["id"])
    with pytest.raises(CalllineError) as caught:
        records.delete_record(store, "client", client["code"], ACTOR)
    assert caught.value.code == "in_use"


def test_actor_required(store, seeder):
    with pytest.raises(CalllineError):
        records.create_record(store, "client", {"name": "x"}, "  ")


def test_get_by_id_and_code(store, seeder):
    client = seeder.seed("client")
    assert records.get_record(store, "client", client["id"])["code"] == client["code"]
    assert records.get_record(store, "client", str(client["id"]))["code"] == client["code"]


def test_list_search_and_pagination(store, seeder):
    for i in range(5):
        seeder.seed("client", name=f"Searchable {i}")
    rows, total = records.list_records(store, "client", search="Searchable", limit=2, offset=4)
    assert total == 5
    assert len(rows) == 1


def test_bad_limit_refused(store):
    with pytest.raises(CalllineError):
        records.list_records(store, "client", limit=0)
    with pytest.raises(CalllineError):
        records.list_records(store, "client", limit=10000)


def test_transition_reason_in_notes(store, seeder):
    client = seeder.seed("client")
    moved = records.transition_record(
        store, "client", client["code"], "active", ACTOR, reason="signed"
    )
    assert "signed" in moved["notes"]


def test_status_in_update_values_refused(store, seeder):
    client = seeder.seed("client")
    with pytest.raises(CalllineError) as caught:
        records.update_record(store, "client", client["code"], {"status": "active"}, ACTOR)
    assert caught.value.code == "unknown_field"
    assert records.get_record(store, "client", client["code"])["status"] == "prospect"


def test_numeric_code_wins_over_id(store, seeder):
    first = seeder.seed("client")
    numeric = records.create_record(
        store, "client", seeder.values("client", {"name": "Numeric"}), ACTOR, code=str(first["id"])
    )
    assert records.get_record(store, "client", str(first["id"]))["code"] == numeric["code"]
