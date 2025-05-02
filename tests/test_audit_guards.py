"""Guards for the audit catalogue: wiring, parameter kinds, uniqueness."""

from __future__ import annotations

import ast
import pathlib

from callline.actions import ACTIONS
from callline.registry import ENTITIES
from callline.reports import REPORTS
from callline.reports_engine import PARAM_KINDS

SRC = pathlib.Path(__file__).resolve().parent.parent / "src" / "callline"


def test_every_report_parameter_kind_is_declared():
    for spec in REPORTS.values():
        for param in spec.params:
            assert param in PARAM_KINDS, (spec.name, param)


def test_audit_reports_cover_every_entity():
    for entity in ENTITIES:
        for suffix in (
            "status_ledger_audit",
            "ageing_audit",
            "monthly_trend_audit",
        ):
            assert f"{entity}_{suffix}" in REPORTS, entity


def test_audit_actions_cover_every_entity():
    for entity in ENTITIES:
        assert any(
            name.startswith(f"{entity}_audit_") and name.endswith("_guard") for name in ACTIONS
        ), entity


def test_catalogue_names_are_unique_and_grouped():
    assert len(REPORTS) == len(set(REPORTS))
    assert len(ACTIONS) == len(set(ACTIONS))
    groups = {spec.group for spec in ENTITIES.values()}
    for spec in REPORTS.values():
        assert spec.group in groups, spec.name
    for spec in ACTIONS.values():
        assert spec.group in groups, spec.name


def test_no_module_declares_duplicate_catalogue_entries():
    for path in sorted(SRC.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names = [
            node.args[0].value
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id in ("report", "guarded_action")
            and node.args
            and isinstance(node.args[0], ast.Constant)
        ]
        assert len(names) == len(set(names)), path.name


def test_every_catalogue_module_is_wired():
    reports_py = (SRC / "reports.py").read_text(encoding="utf-8")
    actions_py = (SRC / "actions.py").read_text(encoding="utf-8")
    for path in sorted(SRC.glob("reports_*.py")):
        if path.name in ("reports_engine.py", "reports_audit.py"):
            continue
        assert path.stem in reports_py, path.name
    for path in sorted(SRC.glob("actions_*.py")):
        if path.name in ("actions_engine.py", "actions_moves.py"):
            continue
        assert path.stem in actions_py, path.name


def test_report_sql_uses_bound_parameters_only():
    for spec in REPORTS.values():
        assert "%(" not in spec.sql and "%s" not in spec.sql, spec.name
        assert "{" not in spec.sql, spec.name
        assert ";" not in spec.sql, spec.name


def test_action_params_are_typed_fields():
    for spec in ACTIONS.values():
        for field in spec.params:
            assert field.kind in (
                "text",
                "int",
                "money",
                "date",
                "stamp",
                "choice",
                "flag",
                "ref",
            ), (spec.name, field.name)
