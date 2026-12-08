## MODIFIED Requirements

### Requirement: Universal installer installs every adapter

The repository SHALL provide an `install.sh` at the repository root that
installs all four supported adapters (opencode, claude-code, codex-cli, dsh)
and the shared orchestrator in one invocation. Running the universal installer
SHALL have the same effect as running each individual adapter installer's
corresponding command.

The universal installer SHALL also deploy the supervision service packaging —
the versioned systemd user unit template and its provisioning document —
through the same shared orchestrator mechanism the adapter installers use, so
that the installed service layout is identical whether the universal installer
or an adapter installer performed the install. The universal installer SHALL
NOT enable, start, or activate the service and SHALL NOT create or modify
operating-system accounts.

#### Scenario: Universal global install deploys every adapter

- **WHEN** an operator runs `bash install.sh --global`
- **THEN** the global installs for opencode, claude-code, codex-cli, and dsh all complete successfully
- **AND** the shared `opsx-plan`, `opsx-run`, and `opsx-watch-plan` executables are installed to `~/.local/bin`

#### Scenario: Universal project install deploys every adapter

- **WHEN** an operator runs `bash install.sh --project /path/to/project`
- **THEN** each adapter's project-scoped artifacts are installed under the project
- **AND** the shared orchestrator runtime is installed under `/path/to/project/.opsx-controller`

#### Scenario: Project install provides a self-contained orchestrator runtime

- **WHEN** an operator runs `bash install.sh --project /path/to/project`
- **THEN** `opsx-plan`, `opsx-run`, and `opsx-watch-plan` are installed to `/path/to/project/.opsx-controller/bin`
- **AND** the `metrics`, `pricing`, `models`, and `orchestrator` runtime packages are installed under `/path/to/project/.opsx-controller/lib`
- **AND** the installed `opsx-plan` runs its subcommands without importing anything from the repository checkout
- **AND** the project runtime directory is ignored by the project's git history while the dsh adapter's tracked `.opsx-controller/dsh` support files are not

#### Scenario: Universal install delegates to adapter installers

- **WHEN** an operator runs the universal installer
- **THEN** each adapter's own `install.sh` is invoked with the same mode and flags rather than the universal installer reimplementing adapter-specific installation logic

#### Scenario: Universal install deploys the same disabled service artifacts

- **WHEN** an operator runs `bash install.sh --global`
- **THEN** the supervision unit template and provisioning document are installed through the shared mechanism, the service is neither enabled nor started, and no operating-system account is created or modified
