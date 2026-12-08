## Why

`orchestrator/opsx-plan.py` has grown to 3,773 lines and now holds both the
run/compile engine and a dozen self-contained operator commands. Every change
to the entrypoint forces a maintainer re-install of the whole runtime, and the
file's size makes review of unrelated commands hard. The hard logic already
lives in `lib/orchestrator/`; the remaining command handlers are a mechanical,
behavior-preserving continuation of that split.

## What Changes

- Extract the self-contained operator command handlers out of
  `orchestrator/opsx-plan.py` into new modules under `lib/orchestrator/`:
  `use`, `status` (including `cmd_status_inner` and its display helpers),
  `approve`, `accept`, `reset`, `run-one`, `archive-plan`, `models`,
  `doctor`, and `logs`.
- The entrypoint keeps subcommand registration (argparse), the
  `opsx-run` executable-name dispatch, and the heavyweight `run`/`compile`
  command bodies, and delegates the extracted commands to the new modules.
- Subcommand names, flags, defaults, exit codes, and stdout/stderr output are
  unchanged. No **BREAKING** changes.
- Existing tests that import the entrypoint for these handlers are updated to
  import from the new modules; no test coverage is removed.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `orchestrator-module-layout`: the entrypoint's retained surface shrinks to
  dispatch, registration, and the run/compile command bodies; the operator
  command handlers are importable modules under `lib/orchestrator/` that do
  not run the CLI on import.

## Impact

- `orchestrator/opsx-plan.py`: ~750 lines removed; imports the new modules.
- New files under `lib/orchestrator/`: one module per extracted command
  (plus a small shared helper module for the plan/positional heuristic).
- `tests/orchestrator/`: import sites for the moved handlers updated.
- Installed runtime: `lib/orchestrator/` ships with the orchestrator, so the
  existing re-install discipline covers the new modules with no installer
  changes.
