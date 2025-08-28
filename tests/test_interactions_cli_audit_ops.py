"""CLI leaves for interactions audit reports, derived from the registry."""

from __future__ import annotations

import pytest

from harness import group_entities, run_json

ENTITIES = group_entities("interactions")


@pytest.mark.parametrize("entity", ENTITIES)
def test_interactions_audit_cli_leaves(db_path, capsys, entity):
    code, payload, _ = run_json(db_path, capsys, "report", f"{entity}_status_ledger_audit")
    assert code == 0 and payload["report"] == f"{entity}_status_ledger_audit"
    assert payload["rows"] == []
    code, payload, _ = run_json(
        db_path, capsys, "report", f"{entity}_ageing_audit", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    code, payload, _ = run_json(db_path, capsys, "report", f"{entity}_monthly_trend_audit")
    assert code == 0 and payload["row_count"] == 0
