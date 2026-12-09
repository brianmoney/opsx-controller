## REMOVED Requirements

### Requirement: Install script

**Reason**: This requirement described an installer that deployed the
`opsx-dsh-worker` shim to `~/.local/bin`, the three `agents/opsx-*.md` role
instruction files to the global and project controller support directories, and
the shared orchestrator runtime through the common installer, and it required a
warning when no `dsh` binary, `npx`, or Node.js build with TypeScript
type-stripping was detectable. DSH execution is unsupported after this change:
the shim and the role files stop being installed, so the shim's own preconditions
and its compiled-prompt dispatch no longer have a subject, and the authoring
support files are the only installed artifacts. The retained install behavior is
restated in the added requirement below.

**Migration**: Run `bash adapters/dsh/install.sh --global` or `--project <path>`
as before; it installs the support README and the `plan-authoring.md` reference
and nothing executable. For plan- and change-level work, use the OpenCode
`opsx-orchestrator` agent; for per-change propose, apply, archive, and verify
work, use the upstream OpenSpec commands and skills. A previously installed shim
or role file is removed when attributable and reported otherwise.

## ADDED Requirements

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

The dsh adapter is authoring-only. Its install SHALL NOT deploy the
`opsx-dsh-worker` worker shim, any `opsx-implementer`, `opsx-reviewer`, or
`opsx-archiver` role instruction file, or any other executable artifact —
including the `plan_validator.py` module and the `opsx-validate` entry point that
`shared-orchestrator-installation` places for the adapters that install the shared
payload — because DSH execution is unsupported and plan- and change-level
execution belongs to the OpenCode `opsx-orchestrator`. The install SHALL remove a
previously deployed shim or role file when it is attributable to OPSX, and SHALL
report and leave in place one that is not.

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

- **WHEN** `~/.local/bin/opsx-dsh-worker` or a previously deployed `agents/`
  role instruction file exists from a previous install
- **THEN** the installer removes it when it is attributable — a byte-identical
  re-render of the adapter source, or the phase-agent generator's marker comment
  for a role file — and reports the path otherwise, leaving it on disk

#### Scenario: Verification reports the dsh inventory

- **WHEN** an operator runs `bash adapters/dsh/install.sh --global --verify`
- **THEN** it reports the two retained authoring files as present, the retired
  shim and role files as absent, and exits zero

#### Scenario: No mode specified

- **WHEN** an operator runs `bash adapters/dsh/install.sh` with no arguments
- **THEN** the script prints a usage message and exits with non-zero code
