## Purpose

Define the common payload the shared-payload adapter installers deploy: the
read-only validator pair, the plan-authoring reference, and model configuration,
with no deterministic runtime. Paths and content are identical regardless of
which client performed the install, and retired copies are removed only when they
can be attributed to OPSX by a re-rendered source comparison or a generator marker,
with the exact-path legacy removals the earlier retirement changes already ship
recorded as an inherited exception. The `dsh` adapter is authoring-only and
installs the reference documents alone, so neither validator placement applies to
it.

## REMOVED Requirements

### Requirement: Every global adapter install deploys the shared orchestrator

**Reason**: This requirement made every global adapter install deploy the
`opsx-plan`, `opsx-run`, and `opsx-watch-plan` executables, the `metrics`,
`pricing`, `models`, `orchestrator`, and `supervisor` runtime packages, the
canonical sample pair, the disabled supervision service packaging, and the
plan-authoring reference in the shared runtime tree, with the installed
`opsx-plan` importing nothing from a checkout. This change stops installing the
deterministic runtime entirely: the OpenCode `opsx-orchestrator` is the only
execution authority, no supported entry point imports those packages, and the
replacement requirement below states the retained shared payload. Leaving the
old requirement live would require an install that contradicts the change's own
inventory and success parameters.

**Migration**: Install the adapter or the root installer as before; the shared
payload is now the validator pair plus the plan-authoring reference at the
client's support directory, and the retired runtime tree is removed by
attribution. An operator who relied on `~/.local/bin/opsx-plan`, `opsx-run`, or
`opsx-watch-plan` runs the `opsx-orchestrator` agent instead — a named Markdown
plan or a standalone already-authored change — and per-change work goes to the
upstream OpenSpec apply and archive skills.

### Requirement: The installed supervisor package includes the model-policy module

**Reason**: This requirement governed the deployed `lib/supervisor` package, its
`model_policy.py` module, the package boundary against `lib.models`, and the
`opsx-plan doctor` supervised-configuration and staleness probes. No installer
deploys `lib/supervisor` after this change and supervision is retiring, so the
module, its import boundary, and its doctor reporting have no subject. The
supervised model roles are not part of the supported role set.

**Migration**: None required. Nothing imports or configures supervised model
policy after this change; an existing `lib/supervisor` tree is removed by the
installer's retired-inventory cleanup, and the remaining supervision runtime
surface is retired by `retire-legacy-execution-and-supervision-runtime`.

### Requirement: Global installs deploy the disabled autopilot service packaging

**Reason**: This requirement made every global install deploy the autopilot unit
template, its plan-binding drop-in template, and the autopilot runbook as inert
data with a bounded restart policy. The autopilot belongs to the deterministic
runtime this change stops installing, so there is no unit template, drop-in, or
runbook to deploy and no restart policy to state.

**Migration**: None. The installed autopilot artifacts are removed by the
installer's retired-inventory cleanup; enabling the unit was always a separate
manual operator step, and that step is no longer offered.

### Requirement: Shared installation remains idempotent and diagnosable

**Reason**: This requirement's diagnosis half was entirely about the installed
deterministic runtime: `opsx-plan doctor` comparing the installed entrypoint and
`orchestrator` package with the repository, reporting a stale content mismatch
from any adapter's install, and reporting a missing package as stale, plus
sample-pair refresh on a repeated install. No installer deploys that entrypoint,
package, or sample pair after this change, so every scenario here loses its
subject. Its idempotence half survives and is restated, together with the
verification mode that replaces doctor as the installer's diagnosis, in the
added requirement below.

**Migration**: Use the installer's verification mode instead of `opsx-plan
doctor`: run the installer, then run the same installer with `--verify`, which
reports a missing retained artifact and a diverged retained copy by path and
exits non-zero. The retreating `opsx-plan doctor` surface itself is retired by
`retire-legacy-execution-and-supervision-runtime`.

## ADDED Requirements

### Requirement: Each shared-payload adapter install deploys exactly the declared retained inventory

Each global and project install by the OpenCode, Claude Code, or Codex CLI
adapter, and each universal installer run, SHALL deploy exactly the retained
shared payload and nothing else from the OPSX retained inventory:

- The read-only validator module `plan_validator.py` installed as
  `~/.local/lib/opsx-controller/plan_validator.py` at global scope and
  `.opsx-controller/lib/plan_validator.py` at project scope.
- The validator entry point `opsx-validate` installed as an executable
  `~/.local/bin/opsx-validate` at global scope and
  `.opsx-controller/bin/opsx-validate` at project scope.
- The client-neutral plan-authoring reference installed as `plan-authoring.md`
  in that client's controller support directory, at global and project scope.
- The resolved model configuration described by the model-configuration
  requirement below.

These two validator placements SHALL satisfy the lookup contract
`scripts/opsx-validate` already implements — `<own dir>/`,
`<own dir>/../lib/opsx-controller/`, then `<own dir>/../lib/` — so the installed
entry point resolves the installed module with no source checkout and no code
change.

The `dsh` adapter is the one exception, and `dsh-adapter` owns the other half of
this rule: its install is authoring-only, deploying the support README and the
`plan-authoring.md` reference and nothing executable — no worker shim, no role
agent file. A dsh install therefore deploys neither the `plan_validator.py`
module nor the `opsx-validate` entry point, and installs no executable at all.
The two requirements do not overlap: this one binds the three adapters that
install the shared payload plus the universal installer, and `dsh-adapter` binds
the authoring-only adapter.

An install SHALL NOT deploy the `opsx-plan`, `opsx-run`, or `opsx-watch-plan`
executables, the `metrics`, `pricing`, `models`, `orchestrator`, or `supervisor`
packages, the canonical sample pair, the supervision or autopilot service
packaging, or the plan-authoring reference under the shared runtime root.

Installed shared payload paths and content SHALL be identical regardless of
whether the OpenCode, Claude Code, or Codex CLI adapter, or the universal
installer, performed the installation.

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
- **THEN** the dsh support directory holds the support README and the
  `plan-authoring.md` reference and nothing else, and that install creates
  neither the `plan_validator.py` module nor the `opsx-validate` entry point at
  either scope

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

### Requirement: Shared payload installation is idempotent and verifiable

The shared payload installation SHALL replace its managed artifacts on repeated
installs, at global and project scope, with no accumulating duplicate, no
installed file whose content lags the repository, and no dependent state between
runs.

The installers SHALL diagnose an installed tree through a verification mode that
performs no write. Verification SHALL report a missing retained artifact and a
retained copy-only artifact whose content differs from the repository source, and
SHALL exit non-zero when either is found. For an install made by one of the
shared-payload adapters, verification SHALL identify the validator module path,
the entry point path and its executable bit, and the plan-authoring reference path
and its installation status, and SHALL run the installed entry point from outside
the checkout as its smoke check; the authoring-only dsh adapter verifies its own
two documents and no validator.

#### Scenario: Repeated install refreshes the payload

- **WHEN** an operator reruns an installer after a retained artifact has changed
  in the repository
- **THEN** the installed copy matches the current repository version

#### Scenario: Verification names a missing retained artifact

- **WHEN** an operator runs the verification mode against a tree in which a
  retained artifact is absent
- **THEN** the missing path is reported and the exit status is non-zero

#### Scenario: Verification names a diverged retained copy

- **WHEN** an installed copy-only retained artifact differs from its repository
  source
- **THEN** the differing path is reported and the exit status is non-zero

#### Scenario: Verification writes nothing

- **WHEN** an operator runs the verification mode against an installed tree
- **THEN** every file and directory in the tree is unchanged, including no
  seeded model configuration file and no `.gitignore` update

### Requirement: Retired installed copies are removed only by attribution

An install SHALL remove a file at a declared retired install path only when it
attributes that file to OPSX under exactly one of two tiers, evaluated in order:

1. **Re-rendered source comparison.** The repository source for that path still
   exists, and a fresh render of that source under the current model environment is
   byte-identical to the installed file. The render SHALL apply the same line-wise
   `{env:OPSX_<ROLE>_MODEL}` and `{env:OPSX_<ROLE>_VARIANT}` substitution the
   install applies, so the compared form is the installed form.
2. **Generated marker.** Tier 1 did not attribute the file, and the file carries
   the phase-agent generator's marker comment —
   `# Generated by scripts/generate-phase-agents.py from <source>; do not edit by
   hand.` in a Markdown body or a Codex `.toml` header, or that comment in its
   `<!-- … -->` HTML form in a dsh role file.

Tier 1 SHALL compare rendered bytes rather than raw source bytes, because an
installed generated agent is a rendered file: the four supervised agents and the
controller-round `opsx-reviewer` are installed after placeholder substitution and
carry no generator marker, so a raw byte comparison never matches them and the
marker tier never sees them.

The attribution render SHALL resolve the model and variant of every role the
rendered source references, including the four supervised roles whose built-in
`OPSX_VARIANT_DEFAULT_*` values the install path no longer carries, so a supervised
agent installed by a previous version still compares byte-for-byte. This table is
attribution-only; the install path resolves the retained roles alone.

The installer SHALL NOT carry a per-path table of content checks for source-absent
retired paths, and SHALL NOT attribute a file by path alone: a file that matches no
tier is reported by path and left on disk. That covers a locally modified legacy
copy, a foreign file at a retired path, and a rendered copy whose model or variant
environment has changed since the install.

A directory SHALL be removed only when every regular file in it is attributed under
tier 1 or 2 and it holds no other file; a directory holding any unattributed file
SHALL be reported by path and left in place.

An install SHALL NOT delete a user configuration, history, plan, telemetry, session,
upstream tooling, or non-OPSX file, and SHALL NOT delete outside the OPSX-owned
install roots. The installer reports only the paths it visits in its declared
inventory; a name adjacent to a declared path is outside the paths the installer
visits, so it is neither removed nor reported.

Verification SHALL exit non-zero for a retired artifact that is present and
attributable, because that is the removal the install failed to perform.
Verification SHALL report an unattributed file at a retired path without treating
it as a failure, since the requirement forbids the installer from removing it.

**Recorded exception — the inherited legacy exact-path cleanup.** The
unconditional exact-path cleanup for the retired ship assets and the superseded
command surfaces SHALL remain exactly as the earlier changes that introduced it
left it, and this change SHALL NOT tighten or loosen it:

```sh
for legacy in opsx-author.md opsx-archive-no-prompt.md opsx-verify-auto.md opsx-review.md opsx-drive.md opsx-ship.md; do
  rm -f "$dest_dir/$legacy"
done
rm -f "$dest_dir/opsx-controller.md"
rm -f "$dest_dir/opsx-ship.md"
rm -rf "$dest_root/opsx-drive"
rm -rf "$dest_root/opsx-ship"
rm -rf "$plugin_dir/skills/opsx-drive"
rm -rf "$plugin_dir/skills/opsx-ship"
```

These paths are removed unconditionally, before attribution is consulted, because
`retire-opsx-ship-conductor` and `remove-legacy-command-surfaces` deleted their
sources: no re-render exists to compare and no marker line exists to match. They
are therefore an inherited exception to the attribution requirement above rather
than a third tier of it. An install SHALL NOT add a condition, content check, or wrapper
around these lines, and SHALL NOT introduce a new installer line naming
`opsx-ship`. Tightening them would require amending the archived changes' pinned
tests — the installer test that writes arbitrary stale content at the ship agent and
command paths and asserts their removal, and the retired-ship-surface suite — which
is a separate decision outside this change. This is the one place the
"never delete a file the installer cannot attribute to OPSX" floor is met by
inherited precedent instead of new content checking, and it is recorded as such.

Verification SHALL report a present file at a declared legacy exact path as a
retired artifact that is present and attributable, and exit non-zero for it,
because the install removes that path unconditionally.

#### Scenario: An attributable legacy copy is removed

- **WHEN** an operator runs an installer on a machine whose
  `~/.local/bin/opsx-plan` matches a fresh render of the repository copy byte for
  byte
- **THEN** the installer removes it and reports the removal by path

#### Scenario: A rendered retired agent is removed by re-render

- **WHEN** `~/.config/opencode/agents/opsx-supervisor.md` exists from a previous
  install, installed with its model placeholders substituted, and a fresh render of
  `adapters/opencode/agents/opsx-supervisor.md` under the current model environment
  is byte-identical to it
- **THEN** the installer removes it and reports the removal by path, even though the
  file carries no generator marker

#### Scenario: A generated marker attributes a drifted source-absent path

- **WHEN** a retired path's installed file carries the phase-agent generator's
  marker comment and either its source is gone or its bytes differ from the
  current render of that source
- **THEN** the installer removes it and reports the removal by path

#### Scenario: A locally modified legacy copy is reported and kept

- **WHEN** a file at a retired path differs from a fresh render of its source and
  carries no generated marker
- **THEN** the installer reports that path as unattributed, leaves the file on disk,
  and completes the install of the retained payload
- **AND** `--verify` reports it without exiting non-zero for it

#### Scenario: A directory holding an unattributed file is reported and kept

- **WHEN** a retired skill directory contains a file that matches neither tier
- **THEN** the installer reports the directory by path and removes nothing
- **AND WHEN** every regular file in that directory is attributed, the installer
  removes the directory with its contents and reports the removal by path

#### Scenario: The inherited legacy exact paths are removed unconditionally

- **WHEN** `~/.config/opencode/agents/opsx-ship.md` and
  `~/.config/opencode/commands/opsx-ship.md` exist with arbitrary content, the
  repository ships no source for either, and neither carries a generated marker
- **THEN** the installer removes both through the exact-path cleanup inherited from
  the earlier retirement changes, with no attribution check applied

#### Scenario: A near-miss name is not visited

- **WHEN** an operator's own file sits at a name that merely resembles a retired
  path — for example `~/.config/opencode/agents/opsx-ship-backup.md`
- **THEN** the installer neither removes nor reports it, because it visits only its
  declared inventory and the declared legacy exact paths

#### Scenario: An operator file beside a retired path survives

- **WHEN** an operator's own file sits in a client configuration directory the
  installer maintains
- **THEN** the install leaves it untouched and the removal report names no
  non-OPSX path
