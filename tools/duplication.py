"""Duplication measurement: duplicate lines, repeated blocks, near-dupes.

Raw counts every non-blank non-comment line; filtered also drops lines
that are pure declaration scaffolding (imports, decorators, closing
brackets, ``declare(``/``ReportSpec(`` shapes) so the gate tracks real
copied logic. Ceilings ratchet down only; a red gate is reported red.
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

CEILINGS = {"filtered_pct": 45.0, "blocks": 500, "near": 3500}
SCAFFOLD = re.compile(
    r"^(from |import |@|\)|,|\]|\($|declare\(|report\(|simple_move\("
    r"|ReportSpec\(|ActionSpec\(|EntitySpec\("
    r"|fields=\(|transitions=flow\(|name=|group=|prefix=|title=|sql=|sql=\("
    r"|alert_|params=|validators=|unique=|label_field=|ENTITIES = "
    r"|\"|text\(|count\(|money\(|pct\(|date_f\(|stamp_f\(|choice\(|flag\(|ref\()"
    # Formatter artifacts: lone argument/keyword lines carry no logic.
    r"|^[A-Za-z_][\w.]*,$|^\},?$|^(try|finally):$"
)


def source_lines(root: Path) -> list[tuple[Path, int, str]]:
    lines: list[tuple[Path, int, str]] = []
    for path in sorted(root.rglob("*.py")):
        if ".venv" in path.parts:
            continue
        for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            stripped = raw.strip()
            if stripped and not stripped.startswith("#"):
                lines.append((path, number, stripped))
    return lines


def duplicate_stats(lines: list[tuple[Path, int, str]]) -> tuple[float, int]:
    counts = Counter(text for _, _, text in lines)
    extra = sum(count - 1 for count in counts.values() if count > 1)
    pct = 100.0 * extra / len(lines) if lines else 0.0
    return pct, extra


def repeated_blocks(lines: list[tuple[Path, int, str]], size: int = 6) -> int:
    seen: dict[tuple[str, ...], int] = defaultdict(int)
    by_file: dict[Path, list[str]] = defaultdict(list)
    for path, _, text in lines:
        by_file[path].append(text)
    for texts in by_file.values():
        for index in range(len(texts) - size + 1):
            seen[tuple(texts[index : index + size])] += 1
    return sum(1 for count in seen.values() if count > 1)


def near_duplicates(root: Path, threshold: float = 0.80) -> int:
    functions: list[tuple[str, set[str]]] = []
    for path in sorted(root.rglob("*.py")):
        if ".venv" in path.parts or "tests" in path.parts:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and len(node.body) >= 4:
                tokens = {
                    child.id if isinstance(child, ast.Name) else type(child).__name__
                    for child in ast.walk(node)
                }
                functions.append((f"{path.name}:{node.name}", tokens))
    pairs = 0
    for index, (_, left) in enumerate(functions):
        for _, right in functions[index + 1 :]:
            union = left | right
            if union and len(left & right) / len(union) >= threshold:
                pairs += 1
    return pairs


def measure(root: Path) -> dict[str, float]:
    lines = source_lines(root)
    filtered = [line for line in lines if not SCAFFOLD.match(line[2])]
    raw_pct, raw_extra = duplicate_stats(lines)
    filtered_pct, filtered_extra = duplicate_stats(filtered)
    return {
        "lines": len(lines),
        "raw_pct": raw_pct,
        "raw_extra": raw_extra,
        "filtered_pct": filtered_pct,
        "filtered_extra": filtered_extra,
        "blocks": repeated_blocks(filtered),
        "near": near_duplicates(root),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--check", action="store_true", help="fail above ceilings")
    args = parser.parse_args(argv)
    stats = measure(Path(args.root))
    print(
        f"duplication raw {stats['raw_pct']:.3f}% extra {int(stats['raw_extra'])} "
        f"filtered {stats['filtered_pct']:.3f}% extra {int(stats['filtered_extra'])} "
        f"blocks {int(stats['blocks'])} near {int(stats['near'])} "
        f"ceilings {CEILINGS['filtered_pct']}/{CEILINGS['blocks']}/{CEILINGS['near']}"
    )
    if args.check and (
        stats["filtered_pct"] > CEILINGS["filtered_pct"]
        or stats["blocks"] > CEILINGS["blocks"]
        or stats["near"] > CEILINGS["near"]
    ):
        print("duplication gate: RED", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
