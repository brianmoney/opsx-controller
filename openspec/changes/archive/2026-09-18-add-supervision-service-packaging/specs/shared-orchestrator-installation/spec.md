## MODIFIED Requirements

### Requirement: Every global adapter install deploys the shared orchestrator

Each global adapter installer SHALL deploy the client-neutral `opsx-plan`,
`opsx-run`, and `opsx-watch-plan` executables to `~/.local/bin` and the
required `metrics`, `pricing`, `models`, `orchestrator`, and `supervisor`
runtime packages to `~/.local/lib/opsx-controller/lib`.

The `orchestrator` runtime package carries the orchestrator implementation
modules that the `opsx-plan` entrypoint imports at startup. The entrypoint is
not self-contained: an installation that omits this package is incomplete and
SHALL be treated as stale.

The `supervisor` runtime package carries the durable supervision ledger
modules. It SHALL be deployed on every global install even though no
subcommand imports it yet, so that intermediate installs performed while
supervision changes land always carry the complete runtime.

Each global adapter installer SHALL additionally deploy the canonical sample
plan pair to `~/.local/lib/opsx-controller/samples`, so that compile prompts
carry a worked example regardless of which repository the orchestrator is
invoked against.

Each global adapter installer SHALL additionally deploy the client-neutral
plan-authoring reference to `~/.local/lib/opsx-controller/plan-authoring.md`.

Each global adapter installer SHALL additionally deploy the supervision service
packaging: the versioned systemd user unit template for the supervision service
host and the provisioning document that describes the manual account, store,
and activation steps. These artifacts SHALL be deployed into the installed
runtime tree, SHALL be replaced on a repeated install, and SHALL be deployed
disabled — the installer SHALL NOT enable, start, or activate the service and
SHALL NOT create or modify operating-system accounts.

The universal installer SHALL deploy the shared orchestrator and the
supervision service packaging through the same mechanism as the adapter
installers, producing an installed layout identical to an adapter-only install.

The installed executable paths, runtime layout, sample paths, reference path,
and service-packaging paths SHALL be identical regardless of whether OpenCode,
Claude Code, Codex CLI, dsh, or the universal installer performed the
installation.

#### Scenario: Claude global install provides the executables

- **WHEN** an operator runs `bash adapters/claude-code/install.sh --global`
- **THEN** `~/.local/bin/opsx-plan`, `~/.local/bin/opsx-run`,
  `~/.local/bin/opsx-watch-plan`, and their runtime libraries are installed

#### Scenario: Codex global install provides the executables

- **WHEN** an operator runs `bash adapters/codex-cli/install.sh --global`
- **THEN** `~/.local/bin/opsx-plan`, `~/.local/bin/opsx-run`,
  `~/.local/bin/opsx-watch-plan`, and their runtime libraries are installed

#### Scenario: dsh global install provides the executables

- **WHEN** an operator runs `bash adapters/dsh/install.sh --global`
- **THEN** `~/.local/bin/opsx-plan`, `~/.local/bin/opsx-run`,
  `~/.local/bin/opsx-watch-plan`, and their runtime libraries are installed

#### Scenario: Universal global install provides the executables

- **WHEN** an operator runs `bash install.sh --global`
- **THEN** `~/.local/bin/opsx-plan`, `~/.local/bin/opsx-run`,
  `~/.local/bin/opsx-watch-plan`, and their runtime libraries are installed

#### Scenario: Global install provides the orchestrator runtime package

- **WHEN** an operator runs any adapter's global installer or the universal installer
- **THEN** `~/.local/lib/opsx-controller/lib/orchestrator` is installed
  alongside the `metrics`, `pricing`, `models`, and `supervisor` packages
- **AND** the installed `opsx-plan` runs its subcommands without importing
  anything from the repository checkout

#### Scenario: Global install provides the supervisor runtime package

- **WHEN** an operator runs any adapter's global installer or the universal
  installer
- **THEN** `~/.local/lib/opsx-controller/lib/supervisor` is installed
  alongside the other runtime packages, and its modules import without
  referencing the repository checkout

#### Scenario: Global install provides the canonical sample pair

- **WHEN** an operator runs any adapter's global installer
- **THEN** the canonical sample plan markdown and its compiled TOML are
  installed under `~/.local/lib/opsx-controller/samples`

#### Scenario: Global install provides the plan-authoring reference

- **WHEN** an operator runs any adapter's global installer
- **THEN** `~/.local/lib/opsx-controller/plan-authoring.md` contains the
  current repository reference document

#### Scenario: Global install provides the disabled supervision service artifacts

- **WHEN** an operator runs any adapter's global installer or the universal
  installer
- **THEN** the supervision unit template and provisioning document are installed
  in the runtime tree, the service is neither enabled nor started, and no
  operating-system account is created or modified

#### Scenario: Installed watcher follows stage logs

- **WHEN** an operator runs the installed `opsx-watch-plan` from a repository
  with `.opsx-plan/logs/`
- **THEN** it follows the newest stage log and switches to a newer stage log
  when one is created
