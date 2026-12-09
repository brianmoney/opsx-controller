# dsh-adapter Specification

## Purpose

Define the DeepSeek Harness (`dsh`) adapter that packages the OpenSpec
controller workflow for dsh, providing the worker shim, role instruction
files, plan-manifest defaults, and installer that drive a single change
through the implement, review, and archive loop.

## Requirements

### Requirement: The dsh installer deploys authoring guidance only

The adapter SHALL provide an install script at `install.sh` supporting:
- `--global`: installs the authoring support README and the `plan-authoring.md`
  reference to the global dsh controller support directory, and nothing else.
- `--project <path>`: installs the authoring support README and the
  `plan-authoring.md` reference to the project controller support directory, and
  nothing else.
- `--verify` and `--dry-run` modifiers, which apply to the selected mode: the
  first asserts the retained dsh inventory is present and the retired inventory
  absent and writes nothing, the second reports what would be installed and
  removed and writes nothing.

The dsh adapter is authoring-only. Its install SHALL NOT deploy a worker shim,
any `opsx-implementer`, `opsx-reviewer`, or
`opsx-archiver` role instruction file, or any other executable artifact —
including the `plan_validator.py` module and the `opsx-validate` entry point that
`shared-orchestrator-installation` places for the adapters that install the shared
payload — because DSH execution is unsupported and plan- and change-level
execution belongs to the OpenCode `opsx-orchestrator`.

The install SHALL remove a previously deployed role instruction file when it
carries the phase-agent generator's marker comment, and SHALL report and leave in
place one that does not. The shim is source-absent after this change: the
repository ships no worker shim source, and an installed shim carries no
generator marker, so the install SHALL report it by path and leave it on disk
rather than delete it by name. `--verify` SHALL report that path without failing,
and SHALL exit zero when the two retained authoring files are present.

The install script SHALL fail with a usage message when no valid mode is
provided.

#### Scenario: Global install deploys authoring guidance only

- **WHEN** an operator runs `bash adapters/dsh/install.sh --global`
- **THEN** the dsh support directory contains exactly the support README and the
  `plan-authoring.md` reference, and no `agents` role files, worker shim,
  `plan_validator.py` module, or `opsx-validate` entry point are installed
  anywhere

#### Scenario: Project install deploys authoring guidance only

- **WHEN** an operator runs `bash adapters/dsh/install.sh --project /path/to/project`
- **THEN** `<path>/.opsx-controller/dsh` contains the support README and the
  `plan-authoring.md` reference and nothing executable, and
  `<path>/.opsx-controller/lib/plan_validator.py` and
  `<path>/.opsx-controller/bin/opsx-validate` are absent

#### Scenario: A legacy shim or role file is removed or reported

- **WHEN** a previously deployed worker shim or `agents/` role
  instruction file exists from a previous install
- **THEN** the installer removes a role instruction file that carries the
  phase-agent generator's marker comment, and reports the shim by path as
  unattributed, leaving it on disk because the repository ships no source to
  re-render

#### Scenario: Verification reports the dsh inventory

- **WHEN** an operator runs `bash adapters/dsh/install.sh --global --verify`
- **THEN** it reports the two retained authoring files as present and exits zero,
  and a stale shim it reports does not make the run fail

#### Scenario: No mode specified

- **WHEN** an operator runs `bash adapters/dsh/install.sh` with no arguments
- **THEN** the script prints a usage message and exits with non-zero code
