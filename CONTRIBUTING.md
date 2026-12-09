# Contributing

## Running the tests

The Python suite uses the standard library; no repo `.venv` is required.

Python (3.11+, standard library):

```bash
python3 -m unittest discover -t . -s tests
```

Run it from the repository root. Discovery picks up any `test_*.py` under
`tests/`, so a new test module is included automatically — add an
`__init__.py` when you create a new test package, or discovery will skip the
directory without saying so.

To run one module or test while iterating, use its current `tests.*` module path. The Python suite runs in CI on every push and pull request (`.github/workflows/test.yml`).

## Why stdlib-only

`opsx-orchestrator` is the model-level plan conductor. It is the thing
that drives your actual OpenSpec changes through implement/review/archive —
the native agent conducts plan-level work. Keep repository validators and helpers
stdlib-only where practical.

## The OpenSpec-driven workflow

Changes to this repo's own behavior are expected to go through the same
OpenSpec change workflow the tool implements: propose a change under
`openspec/changes/<id>/` (proposal, design, tasks, delta specs), implement
it, review it, and archive it. Start with `core/phase-protocol.md` for the
native phase contracts.

Ordinary bug fixes and small, self-contained PRs don't need to go through
the full OpenSpec ceremony — use judgment.
