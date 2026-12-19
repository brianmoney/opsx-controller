# Spec Delta

## MODIFIED Requirements

### Requirement: A universal install's dsh subtree carries no executable or validator

The `dsh` adapter installs the support README, the `plan-authoring.md` reference,
and the generated OPSX mode bundle, so a universal install's dsh subtree SHALL
carry those documents and that bundle and no validator module, no `opsx-validate`
entry point, and no worker shim.

#### Scenario: The universal install writes no executable into the dsh subtree

- **WHEN** an operator runs `bash install.sh --global` and lists the dsh support
  directory
- **THEN** it holds the support README, the `plan-authoring.md` reference, and the
  generated OPSX mode bundle, and no `plan_validator.py` module, no
  `opsx-validate` entry point, and no worker shim

### Requirement: Universal installer deploys every adapter and the retained shared payload

The repository SHALL provide an `install.sh` at the repository root that installs all
four supported adapters (opencode, claude-code, codex-cli, dsh) in one invocation, and
running it SHALL have the same effect as running each individual adapter installer's
corresponding command. The adapter set SHALL remain exactly those four; this change adds no adapter
and removes none.

#### Scenario: Universal global install deploys every adapter

- **WHEN** an operator runs `bash install.sh --global`
- **THEN** the global installs for opencode, claude-code, codex-cli, and dsh all
  complete successfully
- **AND** `~/.local/bin/opsx-validate` and
  `~/.local/lib/opsx-controller/plan_validator.py` are installed
- **AND** the dsh support directory holds the support README, the
  `plan-authoring.md` reference, and the generated OPSX mode bundle, and no
  validator module, `opsx-validate` entry point, or worker shim

#### Scenario: Universal project install deploys every adapter

- **WHEN** an operator runs `bash install.sh --project /path/to/project`
- **THEN** each adapter's project-scoped artifacts are installed under the project
- **AND** the validator pair is installed under
  `/path/to/project/.opsx-controller/lib` and `/path/to/project/.opsx-controller/bin`

#### Scenario: Project install keeps the validator out of git history

- **WHEN** an operator runs `bash install.sh --project /path/to/project`
- **THEN** the project `.opsx-controller` ignore rules cover the installed `lib/`
  and `bin/` directories and the per-change state files, while the dsh adapter's
  tracked `.opsx-controller/dsh` support files are not ignored

#### Scenario: Universal install delegates to adapter installers

- **WHEN** an operator runs the universal installer
- **THEN** each adapter's own `install.sh` is invoked with the same mode and flags
  rather than the universal installer reimplementing adapter-specific
  installation logic

#### Scenario: A universal install deploys no retired artifact

- **WHEN** an operator runs `bash install.sh --global`
- **THEN** no retired executable, runtime package, service packaging, worker
  wrapper, supervised agent, controller-round execution agent, retired skill, or
  usage-emitter plugin is present in any client's installed tree
