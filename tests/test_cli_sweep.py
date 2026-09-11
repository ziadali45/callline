"""Every entity can be added through the CLI with preset values."""

import pytest

from callline.registry import ENTITIES
from harness import run_json


def flag_value(field, value):
    if field.kind == "money":
        return f"{value // 100}.{value % 100:02d}"
    if field.kind == "flag":
        return "true" if value else "false"
    return str(value)


@pytest.mark.parametrize("entity", sorted(ENTITIES))
def test_cli_add_entity(store, seeder, capsys, entity):
    spec = ENTITIES[entity]
    values = seeder.values(entity, {})
    db_path = store.path
    store.close()
    argv = [entity, "add"]
    for field in spec.fields:
        if field.name in values:
            argv += [f"--{field.name.replace('_', '-')}", flag_value(field, values[field.name])]
    code, payload, err = run_json(db_path, capsys, *argv)
    assert code == 0, err
    assert payload["code"] == f"{spec.prefix}-0001"
    assert payload["status"] == spec.statuses[0]
    if spec.label_field in values:
        assert payload[spec.label_field] == values[spec.label_field]
