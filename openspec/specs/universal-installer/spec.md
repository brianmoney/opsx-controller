# universal-installer Specification

## Purpose

Provides a single repository-root installer that deploys every supported adapter and the shared orchestrator in one invocation.

## Requirements

### Requirement: Universal installer supports selection and verification flags

The universal installer SHALL accept `--global`, `--project <path>`, `--verify`,
and `--dry-run` with the same semantics as the adapter installers, and SHALL accept
an `--only <adapter>` flag that limits installation to a subset of adapters. When
`--only` is omitted, all four adapters SHALL be installed. `--dry-run` SHALL be a
preview mode that reports what would be installed and removed and performs no write.

#### Scenario: Installing a subset with --only

- **WHEN** an operator runs `bash install.sh --global --only opencode`
- **THEN** only the opencode adapter is installed globally
- **AND** the claude-code, codex-cli, and dsh adapters are not installed

#### Scenario: Verify flag reports installation status

- **WHEN** an operator runs `bash install.sh --global --verify` after a
  successful install, and separately before any install
- **THEN** the first run reports the retained inventory as present and the
  retired inventory as absent and exits zero, and the second reports the missing
  retained paths and exits non-zero

#### Scenario: Verify flag exits non-zero when a retired artifact is present

- **WHEN** a retired artifact that is attributable — a byte-identical re-render of
  its source, a file carrying the generator marker, or a file at a declared legacy
  exact path — is present and the operator runs `bash install.sh --global --verify`
- **THEN** that path is reported and the exit status is non-zero

#### Scenario: Verify flag reports an unattributable file without failing

- **WHEN** the only retired-looking file on the machine matches neither attribution
  tier
- **THEN** `--verify` reports that path as unattributed, leaves it on disk, and
  still exits zero when the retained inventory is present

#### Scenario: Preview reports the plan and writes nothing

- **WHEN** an operator runs `bash install.sh --global --dry-run`
- **THEN** the report names each retained artifact it would install and each
  retired path it would remove or report
- **AND** no file or directory is created, modified, or deleted

### Requirement: Universal installer preserves existing adapter installers

Each existing adapter `install.sh` SHALL remain directly runnable and SHALL remain
the only implementation of that adapter's installation logic. The universal
installer SHALL NOT remove or alter the standalone adapter installers, and SHALL
NOT reimplement an adapter-specific step.

#### Scenario: Adapter installer still works standalone

- **WHEN** an operator runs `bash adapters/claude-code/install.sh --global`
  directly
- **THEN** the claude-code adapter and the shared payload are installed exactly
  as they are when the universal installer runs that adapter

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

### Requirement: Verification asserts the retained inventory and fails on an attributable retired artifact

`--verify` SHALL be a verification mode that performs no write: it SHALL assert that
the retained inventory is present, and that no retired artifact attributable to OPSX
is present, for each selected adapter at the selected scope, and SHALL exit non-zero
when either assertion fails. A retired path that is present but matches no attribution
tier SHALL be reported by path without failing, because the installers are forbidden
to remove it.

#### Scenario: A failed assertion names the selected adapter and scope

- **WHEN** an operator runs `bash install.sh --global --only codex-cli --verify` on a
  machine where the codex-cli retained inventory is incomplete
- **THEN** the report names the missing retained paths for codex-cli at global scope
  and the exit status is non-zero

### Requirement: A source-absent retired path verifies without failing

A retired path whose producing source this change deleted — the deterministic
executables, the runtime and supervisor packages, the sample pair, and the supervised
and controller-round execution agent copies — is source-absent, and the files a
previous install left there carry no generated marker. `--verify` SHALL report those
paths and SHALL exit zero when the retained inventory is present, and SHALL NOT report
them as a failed removal or delete them.

#### Scenario: A pre-change machine with retired copies verifies zero

- **WHEN** an operator runs `bash install.sh --global --verify` on a machine carrying a
  complete retained inventory and the source-absent copies a previous install left
- **THEN** those copies are reported by path, none is reported as a failed removal, and
  the exit status is zero

### Requirement: A universal install deploys the shared payload through the same mechanism

The universal installer SHALL deploy the retained shared payload through the same
shared mechanism the shared-payload adapter installers use, so the installed layout —
the `plan_validator.py` module, the `opsx-validate` entry point, and the plan-authoring
reference — is identical whether the universal installer or one of the OpenCode,
Claude Code, or Codex CLI adapters performed the install.

#### Scenario: The universal installer lands the payload the adapter installers land

- **WHEN** an operator runs `bash install.sh --global` and then the Claude Code
  adapter's global installer on two otherwise empty machines
- **THEN** the `plan_validator.py` module, the `opsx-validate` entry point, and the
  plan-authoring reference sit at the same paths with the same content on both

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

### Requirement: A universal install deploys no retired artifact

The universal installer SHALL NOT deploy a deterministic runtime executable or runtime
package, a sample plan pair, a supervision or autopilot service unit, template, or
runbook, a supervisor or worker shell wrapper, a supervised agent, a controller-round
execution agent copy, a retired skill, or the usage-emitter plugin. A clean install
into an empty scope SHALL produce none of them.

#### Scenario: A clean universal install of either scope holds no retired artifact

- **WHEN** an operator runs `bash install.sh --global` and `bash install.sh --project
  /path/to/project` into empty scopes and searches both trees
- **THEN** neither tree holds a runtime executable, a runtime package, a service unit,
  template or runbook, a worker wrapper, a supervised agent, a controller-round
  execution agent copy, a retired skill, or a usage-emitter plugin
