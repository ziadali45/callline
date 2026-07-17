import pathlib
import re
import shutil
import subprocess

import callline.actions
import callline.reports
from callline.actions import ACTIONS
from callline.registry import ENTITIES
from callline.reports import REPORTS

ROOT = pathlib.Path(__file__).resolve().parent.parent
FORBIDDEN_TRACKED = (
    "STATE.md",
    "TODO.md",
    "PLAN.md",
    "NOTES.md",
    "SCRATCH.md",
    "__pycache__",
    ".pytest_cache",
    "htmlcov",
)


def tracked_files():
    git = shutil.which("git") or "git"
    out = subprocess.run(
        [git, "ls-files"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return out.stdout.splitlines()


def test_no_forbidden_tracked_files():
    for name in tracked_files():
        for forbidden in FORBIDDEN_TRACKED:
            assert name != ".env" and forbidden not in name, name
        assert not name.endswith((".pyc", ".db", ".log", ".coverage")), name


def test_catalogue_counts():
    # Counts derive from the live registry; the README line must match,
    # so a lost declaration fails here instead of drifting silently.
    leaves = len(ENTITIES) * 6 + len(REPORTS) + len(ACTIONS) + 10
    readme = (ROOT / "README.md").read_text()
    stated = re.search(
        r"declares (\d+) entities, (\d+) reports,\n(\d+) actions, and (\d+) CLI leaves",
        readme,
    )
    assert stated, "README catalogue line missing"
    assert tuple(map(int, stated.groups())) == (
        len(ENTITIES),
        len(REPORTS),
        len(ACTIONS),
        leaves,
    )


def test_module_sizes():
    sizes = []
    for path in (ROOT / "src" / "callline").glob("*.py"):
        lines = len(path.read_text().splitlines())
        sizes.append(lines)
        assert lines <= 320, path.name
    sizes.sort()
    p90 = sizes[int(len(sizes) * 0.9)]
    assert p90 <= 300


def test_clock_seam_only():
    offenders = []
    for path in (ROOT / "src" / "callline").glob("*.py"):
        if path.name == "clock.py":
            continue
        text = path.read_text()
        if re.search(r"datetime\.now|date\.today|time\.time\(\)|date\('now'\)", text):
            offenders.append(path.name)
    assert offenders == []


def test_no_float_cast_in_reports():
    for spec in REPORTS.values():
        assert "AS REAL" not in spec.sql.upper() and "AS FLOAT" not in spec.sql.upper()


def test_migration_matches_specs():
    sql = (ROOT / "src" / "callline" / "schema" / "0001_initial.sql").read_text()
    for spec in ENTITIES.values():
        assert f"CREATE TABLE {spec.table}" in sql
        for field in spec.fields:
            assert re.search(rf"\b{field.name}\b", sql), (spec.name, field.name)


def test_version_single_source():
    import callline

    pyproject = (ROOT / "pyproject.toml").read_text()
    assert f'version = "{callline.__version__}"' in pyproject


def test_catalogue_module_lists_have_no_duplicates():
    for module in (callline.reports, callline.actions):
        names = [m.__name__ for m in module._MODULES]
        assert len(names) == len(set(names)), names
