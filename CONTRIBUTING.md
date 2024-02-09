# Contributing

## Setup

```bash
uv sync --locked
uv run pytest
```

## Quality gates

All of these must pass before a change lands:

- `uv run pytest` — full suite, coverage floor at the measured level.
- `uv run ruff check src tests tools` and `uv run ruff format --check`.
- `uv run mypy` — strict typing on the package.
- `uv run python tools/duplication.py . --check` — duplication ceilings
  ratchet down only; a red gate is reported red.
- `uv run pip-audit --strict` — dependency audit.

## Conventions

- One real, self-contained change per commit, conventional prefixes.
- Delete replaced code in the same commit that replaces it.
- Working notes live outside the repository; never commit them.
- New entities, reports, and actions are declarations first; wire every
  module into the CLI or a declared API in the same change.
- Tests assert outcomes (exact values, error codes, exit codes), not
  shape or counts alone.
