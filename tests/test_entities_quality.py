"""Entity lifecycle sweeps: quality."""

import pytest

from callline import records
from callline.errors import CalllineError
from callline.registry import ENTITIES
from harness import ACTOR

ENTITIES_IN_GROUP = [
    "qa_criterion",
    "qa_evaluation",
    "coaching_session",
    "training_course",
    "training_enrollment",
    "performance_review",
]


@pytest.mark.parametrize("entity", ENTITIES_IN_GROUP)
def test_create_list_show(store, seeder, entity):
    record = seeder.seed(entity)
    spec = ENTITIES[entity]
    assert record["status"] == spec.initial_status
    assert record["code"].startswith(spec.prefix + "-")
    fetched = records.get_record(store, entity, record["code"])
    assert fetched["id"] == record["id"]
    rows, total = records.list_records(store, entity)
    assert total >= 1
    assert record["code"] in {row["code"] for row in rows}


@pytest.mark.parametrize("entity", ENTITIES_IN_GROUP)
def test_transition_to_next_status(store, seeder, entity):
    record = seeder.seed(entity)
    spec = ENTITIES[entity]
    targets = spec.transitions[record["status"]]
    if not targets:
        pytest.skip("terminal initial status")
    moved = records.transition_record(
        store, entity, record["code"], targets[0], ACTOR, reason="sweep"
    )
    assert moved["status"] == targets[0]
    assert "sweep" in moved["notes"]


@pytest.mark.parametrize("entity", ENTITIES_IN_GROUP)
def test_bad_transition_refused(store, seeder, entity):
    record = seeder.seed(entity)
    spec = ENTITIES[entity]
    allowed = set(spec.transitions[record["status"]])
    forbidden = [s for s in spec.statuses if s not in allowed]
    if not forbidden:
        pytest.skip("every status reachable")
    with pytest.raises(CalllineError) as caught:
        records.transition_record(store, entity, record["code"], forbidden[0], ACTOR)
    assert caught.value.code == "bad_transition"


@pytest.mark.parametrize("entity", ENTITIES_IN_GROUP)
def test_unknown_field_refused(store, entity):
    with pytest.raises(CalllineError) as caught:
        records.create_record(store, entity, {"no_such_field": 1}, ACTOR)
    assert caught.value.code == "unknown_field"


@pytest.mark.parametrize("entity", ENTITIES_IN_GROUP)
def test_list_filter_by_status(store, seeder, entity):
    record = seeder.seed(entity)
    rows, total = records.list_records(store, entity, status=record["status"])
    assert total >= 1
    assert all(row["status"] == record["status"] for row in rows)
