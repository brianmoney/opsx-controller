# Spec Delta

## MODIFIED Requirements

### Requirement: The authoring-only dsh install is the one exception to the shared payload

The `dsh` adapter remains the exception to the shared validator payload and
`dsh-adapter` owns that rule: its install deploys the support README,
`plan-authoring.md`, and the generated OPSX mode bundle, and SHALL NOT deploy a
worker shim, a role instruction file, `plan_validator.py`, the `opsx-validate`
entry point, or any other executable outside the generated mode bundle.

#### Scenario: The dsh install and the shared-payload installs agree on what they do not ship

- **WHEN** an operator compares a global dsh install with a global OpenCode, Claude
  Code, or Codex CLI install
- **THEN** the dsh support directory holds the support README, the
  `plan-authoring.md` reference, and the OPSX mode bundle only, and the three
  adapters' shared payload paths in `~/.local/lib/opsx-controller` and
  `~/.local/bin` are identical to each other

### Requirement: Verification identifies the installed validator pair and smoke-tests it

For an install made by one of the shared-payload adapters, verification SHALL
identify the validator module path, the entry point path and its executable bit, and
the plan-authoring reference path and its installation status, and SHALL run the
installed entry point from outside the checkout as its smoke check; the dsh adapter
verifies its own documents and mode bundle and no validator.

#### Scenario: A verification report names the executable bit

- **WHEN** an operator runs the verification mode against a global shared-payload
  install whose `~/.local/bin/opsx-validate` has lost its executable bit
- **THEN** the report names the entry point path and its missing executable bit, the
  smoke check fails, and the exit status is non-zero

### Requirement: Each shared-payload adapter install deploys exactly the declared retained inventory

Each global and project install by the OpenCode, Claude Code, or Codex CLI adapter,
and each universal installer run, SHALL deploy exactly the retained shared payload:
the read-only validator module `plan_validator.py`, at
`~/.local/lib/opsx-controller/plan_validator.py` globally and
`.opsx-controller/lib/plan_validator.py` in a project, and the validator entry point
`opsx-validate`, as an executable `~/.local/bin/opsx-validate` globally and
`.opsx-controller/bin/opsx-validate` in a project.

#### Scenario: Each shared-payload global install deploys the validator pair

- **WHEN** an operator runs the OpenCode, Claude Code, or Codex CLI adapter's
  global installer, or the universal installer
- **THEN** `~/.local/lib/opsx-controller/plan_validator.py` is present and
  `~/.local/bin/opsx-validate` is present and executable

#### Scenario: Each shared-payload project install deploys the validator pair

- **WHEN** an operator runs the OpenCode, Claude Code, or Codex CLI adapter's
  project installer, or the universal installer with `--project <path>`
- **THEN** `<path>/.opsx-controller/lib/plan_validator.py` and the executable
  `<path>/.opsx-controller/bin/opsx-validate` are present

#### Scenario: The dsh install deploys no validator

- **WHEN** an operator runs `bash adapters/dsh/install.sh --global` or
  `bash adapters/dsh/install.sh --project <path>`
- **THEN** the dsh support directory holds the support README, the
  `plan-authoring.md` reference, and the OPSX mode bundle and nothing else, and
  that install creates neither the `plan_validator.py` module nor the
  `opsx-validate` entry point at either scope

#### Scenario: The installed entry point validates outside a checkout

- **WHEN** the installed `opsx-validate` runs from a working directory outside
  the repository checkout
- **THEN** it resolves the installed validator module, produces a validation
  verdict, and reports no unresolved module

#### Scenario: A global install deploys no deterministic runtime

- **WHEN** an operator runs the OpenCode, Claude Code, or Codex CLI adapter's
  global installer, the dsh installer, or the universal installer
- **THEN** no `opsx-plan`, `opsx-run`, or `opsx-watch-plan` executable exists in
  `~/.local/bin`, no runtime package exists under
  `~/.local/lib/opsx-controller/lib`, and no sample pair, systemd unit template,
  or runbook exists under `~/.local/lib/opsx-controller`
