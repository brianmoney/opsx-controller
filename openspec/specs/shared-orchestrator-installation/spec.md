# shared-orchestrator-installation Specification

## Purpose

Define the common orchestrator deployment performed by every global adapter
installer.

## Requirements

### Requirement: Installations resolve model configuration without the deterministic runner

Every global adapter installer, every project adapter installer, and the universal
installer SHALL resolve and validate the four required model roles for the adapter
being installed through the non-runner model-configuration entry point, through the
controller source tree, before writing any installed artifact. Installation SHALL
NOT require the `opsx-plan`, `opsx-run`, or `opsx-watch-plan` executables to be
present on `PATH`, and SHALL NOT invoke any of them to perform model setup.

#### Scenario: A fresh global install resolves with no runner on PATH

- **WHEN** an operator runs a global adapter install with no configuration file, all four `OPSX_<ROLE>_MODEL` values present, and no `opsx-plan` executable on `PATH`
- **THEN** the install seeds the user-global configuration file with the four required roles and completes successfully

#### Scenario: A fresh project install resolves with no runner on PATH

- **WHEN** an operator runs a project adapter install into an empty project with no configuration file, all four `OPSX_<ROLE>_MODEL` values present, and no `opsx-plan` executable on `PATH`
- **THEN** the install resolves models through the entry point and completes successfully

#### Scenario: An incomplete environment aborts before any install write

- **WHEN** an operator runs an install with no configuration file and at least one `OPSX_<ROLE>_MODEL` value missing
- **THEN** the install exits non-zero naming the missing roles, and no installed artifact is written

#### Scenario: An incomplete existing configuration aborts and is not rewritten

- **WHEN** an operator runs an install where an existing configuration file leaves a required role unresolved
- **THEN** the install exits non-zero naming the role and the file, no installed artifact is written, and the file's bytes are unchanged

#### Scenario: An existing four-role configuration installs identically

- **WHEN** an operator runs an install where an existing configuration file resolves all four required roles
- **THEN** the installed artifacts carry the same models and variants they carried before this behavior existed

#### Scenario: A configuration failure leaves the install destination unchanged

- **WHEN** an operator runs an install into a destination that already holds a previous install, and the configuration file is incomplete, unreadable, or unparseable
- **THEN** the install exits non-zero and every file and directory in the destination tree is byte-for-byte identical to what it was before the run

#### Scenario: An advisory variant label installs rather than aborting

- **WHEN** an operator configures the reviewer variant as `xhigh` or another label outside the documented advisory set and runs an install
- **THEN** the install completes, the rendered artifact carries that label verbatim, and any finding about it is reported without changing the exit status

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

### Requirement: Shared payload installation is idempotent and verifiable

The shared payload installation SHALL replace its managed artifacts on repeated
installs, at global and project scope, with no accumulating duplicate, no installed
file whose content lags the repository, and no dependent state between runs.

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

### Requirement: Retired installed copies are removed only by attribution and a source-absent copy is kept

An install SHALL remove a file at a declared retired install path only when it
attributes that file to OPSX under exactly one of two tiers, evaluated in order.
Tier 1 is a re-rendered source comparison: the repository source for that path still
exists, and a fresh render of that source under the current model environment is
byte-identical to the installed file, applying the same line-wise
`{env:OPSX_<ROLE>_MODEL}` and `{env:OPSX_<ROLE>_VARIANT}` substitution the install
applies.

#### Scenario: An attributable legacy copy is removed

- **WHEN** an operator runs an installer on a machine whose
  `~/.local/lib/opsx-controller/plan-authoring.md` matches a fresh render of
  `core/plan-authoring.md` byte for byte
- **THEN** the installer removes it and reports the removal by path

#### Scenario: A generated marker attributes a source-absent retired path

- **WHEN** a retired path's installed file carries the phase-agent generator's
  marker comment and either its source is gone or its bytes differ from the
  current render of that source
- **THEN** the installer removes it and reports the removal by path

#### Scenario: A source-deleted retired executable is reported and kept

- **WHEN** `~/.local/bin/opsx-plan` exists from a pre-change install, the
  repository no longer ships the source it was copied from, and the file carries
  no generated marker
- **THEN** the installer reports that path as unattributed, leaves the file on
  disk, completes the retained install, and `--verify` reports it without exiting
  non-zero for it

#### Scenario: A source-deleted retired directory is reported and kept

- **WHEN** `~/.local/lib/opsx-controller/lib/supervisor` exists from a pre-change
  install and the repository ships no `lib/supervisor` source
- **THEN** the installer reports the directory by path and removes nothing, and
  no file inside it is deleted by name alone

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

### Requirement: A fresh install seeds the user-global configuration file with the four required roles

When no configuration file exists and the ambient environment supplies all four
required `OPSX_<ROLE>_MODEL` values, the install SHALL seed the user-global
configuration file with exactly the four required roles and their resolved variants,
and SHALL complete. An existing configuration that resolves all four required roles
SHALL install the same effective models and variants it installed before this
behavior existed.

#### Scenario: A seeded file carries exactly the four required roles

- **WHEN** an operator runs a global adapter install with no configuration file and
  all four `OPSX_<ROLE>_MODEL` values present
- **THEN** the seeded user-global configuration file defines exactly the four required
  roles with the variants those values resolved, and no other role

### Requirement: An unresolved required role aborts the install before any write

When a required role cannot be resolved — because no file exists and the environment
is incomplete, or because an existing configuration file does not define it — the
install SHALL abort with a non-zero exit before writing any installed artifact and
SHALL name the unresolved role and the configuration file that must define it, and
the existing configuration file SHALL remain unchanged.

#### Scenario: An unresolved role names the file that must define it

- **WHEN** an operator runs an install whose existing configuration file leaves the
  `archiver` role undefined and the environment supplies no archiver model
- **THEN** the install exits non-zero naming `archiver` and that configuration file,
  no installed artifact is written, and the file's bytes are unchanged

### Requirement: An unreadable configuration file aborts the install and leaves the destination tree unchanged

When a present configuration file cannot be read or cannot be parsed as TOML, the
install SHALL abort with a non-zero exit before writing any installed artifact,
naming that file, and both the configuration file and the install destination tree
SHALL remain unchanged. A fail-closed install SHALL leave the entire install
destination tree unchanged — every installed artifact and directory, not only the
agent files.

#### Scenario: An unparseable file aborts before the agent directory is touched

- **WHEN** an operator runs an install into a destination holding a previous install,
  and the configuration file holds invalid TOML
- **THEN** the install exits non-zero naming that file, and the destination's agent
  files are byte-for-byte identical to what they were before the run

### Requirement: Validation findings are reported and an advisory variant label installs verbatim

Validation findings about identifier syntax or reasoning-variant labels SHALL be
reported and SHALL NOT abort an installation, and an advisory variant label outside
a documented set SHALL be installed verbatim rather than rejected.

#### Scenario: A non-blocking identifier finding does not fail the install

- **WHEN** an install resolves a role whose identifier syntax the selected adapter
  warns about and a second role whose variant label sits outside the documented set
- **THEN** both findings are reported, the rendered artifacts carry the resolved
  identifier and label verbatim, and the install exits zero

### Requirement: The shared payload also carries the plan-authoring reference and the resolved model configuration

Each global and project install by the OpenCode, Claude Code, or Codex CLI adapter,
and each universal installer run, SHALL also deploy the client-neutral plan-authoring
reference `plan-authoring.md` in that client's controller support directory, at global
and project scope, and the resolved model configuration this capability's
model-configuration requirement describes, and no other artifact from the OPSX
retained inventory.

#### Scenario: A project install places the reference in the client support directory

- **WHEN** an operator runs the Claude Code adapter's project installer into a project
  directory
- **THEN** that client's project-scoped controller support directory holds the
  `plan-authoring.md` reference and the resolved model configuration, and no other
  retained artifact appears there

### Requirement: An install deploys no retired executable, package, sample, or service packaging

An install SHALL NOT deploy the `opsx-plan`, `opsx-run`, or `opsx-watch-plan`
executables, the `metrics`, `pricing`, `models`, `orchestrator`, or `supervisor`
packages, the canonical sample pair, the supervision or autopilot service packaging,
or the plan-authoring reference under the shared runtime root.

#### Scenario: A universal install leaves the shared runtime root authoring-free

- **WHEN** an operator runs the universal installer globally and lists
  `~/.local/lib/opsx-controller`
- **THEN** it holds the validator module and no `metrics`, `pricing`, `models`,
  `orchestrator`, or `supervisor` package, no sample pair, no service packaging, and
  no plan-authoring reference

### Requirement: The installed validator pair satisfies the entry point's lookup contract

The validator module and entry point placements SHALL satisfy the lookup contract
`scripts/opsx-validate` already implements — `<own dir>/`,
`<own dir>/../lib/opsx-controller/`, then `<own dir>/../lib/` — so the installed entry
point resolves the installed module with no source checkout and no code change.

#### Scenario: A moved entry point still resolves the module

- **WHEN** the installed `opsx-validate` entry point runs from a directory outside
  both the checkout and the install roots
- **THEN** it resolves `plan_validator.py` through one of the three lookup locations
  and reports no unresolved module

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

### Requirement: Tier 1 compares rendered bytes and resolves every referenced role

Tier 1 SHALL compare rendered bytes rather than raw source bytes, because an installed
generated agent is a rendered file, so the compared form is the installed form. The
attribution render SHALL resolve the model and variant of every role the rendered
source references. The tier table is attribution-only; the install path resolves the
retained roles alone.

#### Scenario: An agent rendered under another variant environment is not tier 1

- **WHEN** an installed generated agent was rendered while a different
  `OPSX_<ROLE>_VARIANT` was exported
- **THEN** the current render differs, tier 1 does not attribute it, and the
  installer neither removes it nor reports it as attributable under tier 1

### Requirement: Tier 2 attributes a file by the phase-agent generator's marker

Tier 2 SHALL attribute the file tier 1 did not, when the file carries the phase-agent
generator's marker comment — `# Generated by scripts/generate-phase-agents.py
from <source>; do not edit by hand.` — in a Markdown body or a Codex `.toml` header,
or that comment in its `<!-- … -->` HTML form in a dsh role file.

#### Scenario: A marker in its HTML form attributes a dsh role file

- **WHEN** an installed dsh role file carries the generator invocation and the
  do-not-edit clause inside an HTML comment, and tier 1 cannot attribute it
- **THEN** tier 2 attributes the file and the installer removes it

### Requirement: A source-deleted retired path stays in the retired inventory without a source mapping

A retired path whose producing source this change deletes is source-absent: the
executables (`opsx-plan`, `opsx-run`, `opsx-watch-plan`, `opsx-supervise`,
`opsx-worker-exec`, the retired DSH worker shim), the `lib/orchestrator`,
`lib/supervisor`, `samples`, and autopilot-unit sources, and the supervised and
controller-round execution agent sources are deleted here, and the retired inventory
SHALL carry no source mapping for them rather than a mapping to a file that no longer
exists.

#### Scenario: A deleted source leaves no mapping behind

- **WHEN** the installer's declared retired inventory is read after this change
- **THEN** `opsx-run`, `opsx-supervise`, `opsx-worker-exec`, `lib/orchestrator`,
  `lib/supervisor`, `samples`, and the autopilot-unit paths appear with no producing
  source path

### Requirement: A source-absent retired path is attributable only under tier 2

The installed paths of a source-absent retired artifact SHALL remain in the declared
retired inventory, so removal and verification still visit and name them. Such a path
is attributable only under tier 2: a wrapper, a shim, a package file, or a supervised
agent installed by a previous version carries no generator marker, so it SHALL be
reported by path and left on disk.

#### Scenario: A source-absent wrapper is named and kept

- **WHEN** an executable installed by a previous version sits in
  `~/.local/lib/opsx-controller/lib/supervisor` and carries no generator marker
- **THEN** the installer reports that path and leaves both the file and its directory
  on disk

### Requirement: No retired file is attributed by path alone and no third tier is added

A retired file SHALL NOT be deleted by path name alone, and this change SHALL NOT add
a third tier, a pinned-content table, or an unconditional removal line. The installer
SHALL NOT carry a per-path table of content checks for source-absent paths, and SHALL
NOT attribute a file by path alone: a file that matches no tier is reported by path
and left on disk.

#### Scenario: A foreign file at a retired path is kept

- **WHEN** an operator's own script sits at a path the declared retired inventory
  names and matches neither tier
- **THEN** the installer reports that path and deletes nothing at it

### Requirement: A retired directory is removed only when every file in it is attributed

A directory SHALL be removed only when every regular file in it is attributed under
tier 1 or 2 and it holds no other file; a directory holding any unattributed file
SHALL be reported by path and left in place.

#### Scenario: A partly attributable directory is kept whole

- **WHEN** a retired skill directory holds one generated agent with its marker and one
  operator-written file
- **THEN** the installer removes no file inside it, reports the directory by path, and
  leaves the directory in place

### Requirement: An install deletes no user data and reports only the paths it visits

An install SHALL NOT delete a user configuration, history, plan, telemetry, session,
upstream tooling, or non-OPSX file, and SHALL NOT delete outside the OPSX-owned
install roots. The installer reports only the paths it visits in its declared
inventory; a name adjacent to a declared path is outside the paths the installer
visits, so it is neither removed nor reported.

#### Scenario: A plan document under an install root survives

- **WHEN** an operator's own plan document sits under an OPSX-owned install root
- **THEN** the installer deletes nothing at that path and its report names no non-OPSX
  path

### Requirement: Verification fails a present attributable retired artifact and reports the rest

Verification SHALL exit non-zero for a retired artifact that is present and
attributable, and SHALL report an unattributed file at a retired path without treating
it as a failure. A machine that still holds a pre-change install therefore verifies
successfully: its surviving retained artifacts are present, its retired source-absent
copies are reported by path, and the operator removes them by hand if they are
unwanted.

#### Scenario: A pre-change machine verifies successfully

- **WHEN** an operator runs the verification mode on a machine carrying a complete
  retained install and several source-absent retired copies
- **THEN** the report names those copies, treats none of them as a failed removal, and
  the exit status is zero

### Requirement: The inherited legacy exact-path cleanup is not tightened or loosened

The unconditional exact-path cleanup for the retired ship assets and the superseded
command surfaces SHALL NOT be tightened or loosened. This is the one place the "never
delete a file the installer cannot attribute to OPSX" floor is met by inherited
precedent instead of new content checking, and it is recorded as such.

#### Scenario: The cleanup lines are unchanged by this change

- **WHEN** the installer's legacy cleanup lines are compared with the lines the
  earlier retirement changes left
- **THEN** they are identical, and no attribution check has been inserted before them

### Requirement: The legacy exact-path cleanup adds no condition, wrapper, or ship line

An install SHALL NOT add a condition, content check, or wrapper around these lines,
and SHALL NOT introduce a new installer line naming `opsx-ship`. Those paths are
removed unconditionally, before attribution is consulted, because
`retire-opsx-ship-conductor` and `remove-legacy-command-surfaces` deleted their
sources: no re-render exists to compare and no marker line exists to match, so they
are an inherited exception to the attribution requirement above rather than a third
tier of it.

#### Scenario: A pre-change ship asset is removed without any tier matching it

- **WHEN** a superseded command surface file exists at a declared legacy exact path
  with arbitrary content and no source and no marker
- **THEN** the cleanup removes it before attribution is consulted, and no tier is
  recorded as having attributed it

### Requirement: The inherited legacy cleanup removes exactly these paths

The unconditional exact-path cleanup SHALL remain exactly as the earlier changes that
introduced it left it:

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

#### Scenario: The cleanup covers the six loop names and the four directory removals

- **WHEN** a previous install deployed `opsx-author.md`, `opsx-archive-no-prompt.md`,
  `opsx-verify-auto.md`, `opsx-review.md`, `opsx-drive.md`, `opsx-ship.md`,
  `opsx-controller.md`, and the `opsx-drive` and `opsx-ship` directories
- **THEN** one install removes every one of those paths at both the destination
  directory, the destination root, and the plugin skills directory

### Requirement: Verification fails a present file at a declared legacy exact path

Verification SHALL report a present file at a declared legacy exact path as a retired
artifact that is present and attributable, and SHALL exit non-zero for it, because the
install removes that path unconditionally.

#### Scenario: A surviving ship command file fails verification

- **WHEN** `~/.config/opencode/commands/opsx-ship.md` exists and the operator runs the
  verification mode
- **THEN** the report names that path as a retired artifact present and attributable,
  and the exit status is non-zero

### Requirement: Verification reports a missing or diverged retained artifact and exits non-zero

The installers SHALL diagnose an installed tree through a verification mode that
performs no write. Verification SHALL report a missing retained artifact and a
retained copy-only artifact whose content differs from the repository source, and
SHALL exit non-zero when either is found.

#### Scenario: One verification run names both the absent and the diverged artifact

- **WHEN** an operator runs the verification mode against a tree that has lost one
  retained artifact and whose copy of another differs from the repository source
- **THEN** both paths are reported in the same run and the exit status is non-zero

### Requirement: The installed shared payload is identical whichever installer performed it

Installed shared payload paths and content SHALL be identical regardless of whether
the OpenCode, Claude Code, or Codex CLI adapter, or the universal installer, performed
the installation.

#### Scenario: Two installers leave the same payload bytes at both scopes

- **WHEN** an operator compares a global install made by the Codex CLI adapter with one
  made by the universal installer, and the same pair at project scope
- **THEN** the payload paths and their content are identical within each scope
