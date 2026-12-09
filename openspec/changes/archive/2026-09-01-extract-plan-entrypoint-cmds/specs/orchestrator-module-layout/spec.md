## MODIFIED Requirements

### Requirement: The entrypoint retains the command-line surface

`orchestrator/opsx-plan.py` SHALL remain the executable entrypoint and SHALL
continue to own subcommand registration and dispatch. Moving a command's
implementation into a module SHALL NOT change the subcommand's name, flags,
defaults, exit codes, or output.

The entrypoint SHALL retain the bodies of the `run` and `compile` subcommands
and the `opsx-run` executable-name dispatch, because those share the stage
dispatch, reconcile, and model-environment machinery that stays in the
entrypoint. The self-contained operator command handlers — `use`, `status`,
`approve`, `accept`, `reset`, `run-one`, `archive-plan`, the `models` group
(`show`, `env`, `init`), `doctor`, and `logs` — SHALL live in importable
modules under `lib/orchestrator/` named for the concern they own, and the
entrypoint SHALL delegate each of these subcommands to its module. Each
extracted module SHALL be importable as `lib.orchestrator.<module>` without
executing the CLI.

#### Scenario: Subcommand invocation is unchanged

- **WHEN** an operator runs any `opsx-plan` subcommand with any combination of
  flags accepted before this change
- **THEN** the command is accepted, produces byte-identical output for
  identical repository, plan, state, and telemetry inputs, and exits with the
  same status code

#### Scenario: Help output is unchanged

- **WHEN** an operator runs `opsx-plan --help` or any subcommand's `--help`
- **THEN** the listed subcommands and their flags are the same as before the
  extraction

#### Scenario: An extracted command module is imported without running the CLI

- **WHEN** a test or tool imports the module that owns an extracted command
  handler (for example the `status` module)
- **THEN** the import succeeds, no argument parsing occurs, no process is
  spawned, and no file under `.opsx-plan/` is read or written

#### Scenario: The entrypoint still owns run and compile

- **WHEN** the `run` or `compile` subcommand executes
- **THEN** its body runs from the entrypoint module, and the stage dispatch,
  reconcile, and model-environment machinery it relies on resolve within the
  entrypoint

### Requirement: Test modules mirror the source modules they cover

Tests for an extracted module SHALL live in a test module named for it, rather
than remaining in the aggregate `tests/orchestrator/test_opsx_plan.py`. Moved
tests SHALL keep their assertions; only the import target and any monkeypatch
target SHALL change.

Where a moved test patches a definition, it SHALL patch that definition in the
module where the calling code resolves it, so the patch remains effective.
Tests for definitions that remain in the entrypoint SHALL continue to load the
entrypoint module by file path, since the entrypoint is not importable as a
package module.

#### Scenario: Moved tests are discovered

- **WHEN** the suite is discovered from the repository root
- **THEN** the new test modules are collected, and the total test count is at
  least the pre-extraction count

#### Scenario: A patch applied to the wrong module is detected

- **WHEN** a moved test patches a definition that the code under test resolves
  from a different module
- **THEN** the test fails rather than silently exercising the real definition
