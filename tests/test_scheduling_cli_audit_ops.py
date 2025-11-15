"""CLI leaves for scheduling audit reports, derived from the registry."""

from __future__ import annotations

from harness import audit_cli_cases, cli_empty_reports, group_entities

ENTITIES = group_entities("scheduling")


def test_scheduling_audit_cli_leaves(db_path, capsys):
    cli_empty_reports(db_path, capsys, audit_cli_cases(ENTITIES))
