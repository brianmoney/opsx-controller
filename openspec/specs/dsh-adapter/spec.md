# dsh-adapter Specification

## Purpose

Define the DeepSeek Harness (`dsh`) adapter that packages the OpenSpec
controller workflow for dsh, providing the worker shim, role instruction
files, plan-manifest defaults, and installer that drive a single change
through the implement, review, and archive loop.

## Requirements

### Requirement: The dsh installer deploys authoring guidance only

`install.sh` SHALL support `--global` and `--project <path>`, each installing only
the support README and `plan-authoring.md` into that scope's dsh controller support
directory, and nothing else.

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

### Requirement: The dsh adapter installs no executable artifact

The dsh adapter is authoring-only: its install SHALL NOT deploy a worker shim, an
`opsx-implementer`, `opsx-reviewer`, or `opsx-archiver` role instruction file, or
any other executable artifact, including `plan_validator.py` and the
`opsx-validate` entry point that `shared-orchestrator-installation` places for the
adapters that install the shared payload, because DSH execution is unsupported and
plan- and change-level execution belongs to the OpenCode `opsx-orchestrator`.

#### Scenario: Only documentation reaches the target directory

- **WHEN** either install mode runs on a machine with no prior dsh install
- **THEN** every path it writes is a Markdown document, and no executable, module,
  or role instruction file appears in either scope

### Requirement: The dsh installer verifies and previews without writing

The `--verify` and `--dry-run` modifiers SHALL apply to the selected mode and
SHALL write nothing: `--verify` SHALL assert that the retained dsh inventory is
present and the retired inventory absent, and `--dry-run` SHALL report what would
be installed and removed. With no valid mode provided, `install.sh` SHALL fail
with a usage message.

#### Scenario: Verify and dry-run write nothing

- **WHEN** an operator runs `bash adapters/dsh/install.sh --global --verify` or
  `bash adapters/dsh/install.sh --global --dry-run`
- **THEN** the run reports the retained inventory as present or the planned
  install and removal, and the dsh support directory is unchanged

### Requirement: The dsh installer removes attributed role files only

The install SHALL remove a previously deployed role instruction file when it
carries the phase-agent generator's marker comment, and SHALL report by path and
leave on disk a legacy worker shim or a role file that does not carry it, because
the repository ships no shim source and an installed shim carries no generator
marker. `--verify` SHALL report that path without failing, and SHALL exit zero when
the two retained authoring files are present.

#### Scenario: An unattributed legacy artifact is reported, not deleted

- **WHEN** an installed worker shim or markerless role file is found on a
  verified machine
- **THEN** it is named by path, remains on disk, and the verification exit stays
  zero because both retained authoring files are present
