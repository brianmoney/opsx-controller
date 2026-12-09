## Purpose

Provide one repository-root installer that deploys every supported adapter and
the retained shared payload in one invocation, with the same mode, preview, and
verification semantics an adapter installer offers.

## REMOVED Requirements

### Requirement: Universal installer installs every adapter

**Reason**: This requirement made the root installer deploy all four adapters
plus the shared orchestrator runtime, and it carried two scenarios about that
runtime: a self-contained project runtime with `opsx-plan`, `opsx-run`, and
`opsx-watch-plan` under `<project>/.opsx-controller/bin` and the `metrics`,
`pricing`, `models`, and `orchestrator` packages under its `lib`, and a global
install that deploys the supervision unit template and provisioning document.
This change stops installing the deterministic runtime and the supervision
packaging, so those scenarios have no artifact left to place. The adapter-set and
delegation content survives and is restated, with the retained shared payload, in
the added requirement below.

**Migration**: Run `bash install.sh --global` or `bash install.sh --project
<path>` exactly as before. The shared payload is now the validator pair —
`plan_validator.py` and `opsx-validate` — installed at the same roots the runtime
used, and the removed runtime, sample pair, and service packaging are cleaned up
by attribution on the same run.

## MODIFIED Requirements

### Requirement: Universal installer supports selection and verification flags

The universal installer SHALL accept `--global`, `--project <path>`, `--verify`,
and `--dry-run` with the same semantics as the adapter installers, and SHALL
accept an `--only <adapter>` flag that limits installation to a subset of
adapters. When `--only` is omitted, all four adapters SHALL be installed.

`--verify` SHALL be a verification mode that performs no write: it SHALL assert
that the retained inventory is present and that the retired inventory is absent
for each selected adapter at the selected scope, and it SHALL exit non-zero when
either assertion fails. `--dry-run` SHALL be a preview mode that reports what
would be installed and removed and performs no write.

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

## ADDED Requirements

### Requirement: Universal installer deploys every adapter and the retained shared payload

The repository SHALL provide an `install.sh` at the repository root that
installs all four supported adapters (opencode, claude-code, codex-cli, dsh) in
one invocation. Running the universal installer SHALL have the same effect as
running each individual adapter installer's corresponding command. The adapter
set SHALL remain exactly those four; this change adds no adapter and removes
none.

The universal installer SHALL deploy the retained shared payload through the same
shared mechanism the shared-payload adapter installers use, so the installed
layout — the `plan_validator.py` module, the `opsx-validate` entry point, and the
plan-authoring reference — is identical whether the universal installer or one of
the OpenCode, Claude Code, or Codex CLI adapters performed the install. The
`dsh` adapter installs the support README and the `plan-authoring.md` reference
only, so a universal install's dsh subtree carries those two documents and no
executable and no validator module.

The universal installer SHALL NOT deploy a deterministic runtime executable or
runtime package, a sample plan pair, a supervision or autopilot service unit,
template, or runbook, a supervisor or worker shell wrapper, a supervised agent, a
controller-round execution agent copy, a retired skill, or the usage-emitter
plugin.

#### Scenario: Universal global install deploys every adapter

- **WHEN** an operator runs `bash install.sh --global`
- **THEN** the global installs for opencode, claude-code, codex-cli, and dsh all
  complete successfully
- **AND** `~/.local/bin/opsx-validate` and
  `~/.local/lib/opsx-controller/plan_validator.py` are installed
- **AND** the dsh support directory holds the support README and the
  `plan-authoring.md` reference and nothing executable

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
