## Purpose

Define how adapters support per-adapter, per-role model configuration and resolution, enabling operators to select different models for different roles and adapters without modifying installation artifacts.

## Requirements

### Requirement: Model resolution follows a defined precedence order

Resolution of a `(adapter, role)` pair SHALL apply the following sources in order, highest precedence first:

1. `[adapters.<adapter>].<role>` in the repository-local configuration file
2. `[adapters.<adapter>].<role>` in the user-global configuration file
3. `[defaults].<role>` in the repository-local configuration file, then in the user-global configuration file
4. the ambient `OPSX_<ROLE>_MODEL` environment variable
5. unresolved

A configuration file value SHALL take precedence over the ambient environment variable for the same role.

The reasoning-variant key `<role>_variant` SHALL be resolved through the same ladder in the same order, using the ambient `OPSX_<ROLE>_VARIANT` variable as its final source, so a variant configured in a file outranks an exported variant for the same role.

A value that is empty or whitespace-only after trimming SHALL be treated as absent, in both a configuration file and the ambient environment.

When a role resolves to no value from any source, the role SHALL be reported as unresolved rather than defaulted to an arbitrary model.

Resolution SHALL record the source of each resolved value so that it can be reported to the operator.

#### Scenario: Configuration file overrides an exported environment variable

- **WHEN** `OPSX_IMPLEMENTER_MODEL` is exported in the environment and `[adapters.claude-code].implementer` is set in the configuration file
- **THEN** resolving the `implementer` role for `claude-code` returns the configuration file value and reports the configuration file as its source

#### Scenario: Environment variable is used when no file entry exists

- **WHEN** no configuration file exists at either location and `OPSX_REVIEWER_MODEL` is exported
- **THEN** resolving the `reviewer` role returns the exported value and reports the environment variable as its source

#### Scenario: Repository-local file overrides the user-global file

- **WHEN** both configuration files define `[adapters.opencode].controller`
- **THEN** resolution returns the repository-local value

#### Scenario: A role with no source is unresolved

- **WHEN** no configuration file defines the `archiver` role for the active adapter or in `[defaults]`, and `OPSX_ARCHIVER_MODEL` is unset or empty
- **THEN** resolution reports the `archiver` role as unresolved

#### Scenario: Variant values follow the same precedence ladder

- **WHEN** `[defaults].reviewer_variant` is set in the repository-local file, a different `reviewer_variant` is set in the user-global file, and `OPSX_REVIEWER_VARIANT` is also exported
- **THEN** resolution returns the repository-local `[defaults]` variant, reports that file as the variant source, and does not use the exported value

#### Scenario: A variant is resolved from the ambient environment when no file entry exists

- **WHEN** no configuration file selects a variant and `OPSX_REVIEWER_VARIANT` is exported
- **THEN** resolution returns that label as the `reviewer` variant and reports the ambient environment as its source

### Requirement: Model resolution degrades safely on missing or malformed input

Resolution SHALL succeed when no configuration file exists at either location, falling through to the ambient environment.

Resolution SHALL succeed when invoked outside any git repository, in which case only the user-global configuration file is consulted.

When a configuration file exists but cannot be parsed as TOML, resolution SHALL fail with an error naming the offending file rather than silently ignoring it.

#### Scenario: No configuration file present

- **WHEN** neither `~/.config/opsx-controller/models.toml` nor a repository-local override exists
- **THEN** resolution completes using the ambient environment and does not raise an error

#### Scenario: Resolution outside a repository

- **WHEN** resolution is requested with no repository context
- **THEN** only the user-global configuration file and the ambient environment are consulted

#### Scenario: Malformed configuration file fails loudly

- **WHEN** a configuration file exists but contains invalid TOML
- **THEN** resolution fails with an error that names the file path

### Requirement: Resolved identifiers are validated against adapter identifier syntax

The system SHALL validate resolved model identifiers against the identifier syntax the target adapter accepts, for each of the four required roles.

A resolved identifier containing `/` SHALL be reported as invalid for the `claude-code` adapter, because the Claude Code CLI rejects provider-prefixed identifiers.

A resolved identifier not containing `/` SHALL be reported as invalid for the `opencode` adapter, because OpenCode requires the `provider/model` form.

A resolved reasoning-variant label SHALL be treated as a pass-through value: it SHALL be exported by the entry point and baked into the installed artifact verbatim, SHALL NOT be rejected, and SHALL NOT by itself make a role unresolved or change the exit status. A label outside the documented known variant label set SHALL be reported as an advisory finding naming the role and the label.

The documented known variant label set SHALL be advisory only and SHALL NOT act as an admission filter, because variant vocabularies are provider- and model-specific and the OpenCode reviewer default already installed by this repository is `xhigh`, which the advisory set does not list. A label outside that set, including `xhigh`, SHALL resolve, SHALL be exported, and SHALL install without an error exit.

Validation SHALL report every violating role rather than stopping at the first.

A reported violation SHALL NOT by itself make the role unresolved and SHALL NOT by itself abort an installation. Aborting remains reserved for an unresolved required role or a configuration file that cannot be read or parsed, so a configuration that installs today SHALL NOT stop installing because of a reported identifier or variant finding.

#### Scenario: Provider-prefixed identifier is rejected for Claude Code

- **WHEN** the `implementer` role resolves to `deepseek/deepseek-v4-pro` for the `claude-code` adapter
- **THEN** validation reports that role as carrying a provider-prefixed identifier that Claude Code does not accept

#### Scenario: Bare identifier is rejected for OpenCode

- **WHEN** the `reviewer` role resolves to `gpt-5.4` for the `opencode` adapter
- **THEN** validation reports that role as missing the required `provider/` prefix

#### Scenario: Multiple violations are all reported

- **WHEN** two roles resolve to identifiers that violate the active adapter's syntax
- **THEN** validation reports both roles

#### Scenario: A reported violation does not abort installation

- **WHEN** installers resolve models for an adapter whose four required roles all resolve but one identifier violates that adapter's syntax
- **THEN** installation proceeds with the resolved value and the violation is reported, naming the role

#### Scenario: A variant label outside the accepted set is reported

- **WHEN** the `reviewer` role resolves a variant label the target adapter does not accept
- **THEN** validation reports the role and the label and installation is not aborted on that account

#### Scenario: The shipped xhigh variant resolves and installs without error

- **WHEN** the `reviewer` role resolves the variant label `xhigh`, which the documented advisory label set does not list
- **THEN** resolution succeeds, the label is exported and baked into the installed artifact verbatim, and no error exit or unresolved role results

#### Scenario: An unknown variant label is reported without failing resolution

- **WHEN** the `reviewer` role resolves a variant label that is neither in the advisory set nor a known provider label
- **THEN** the label is reported once naming the role and the label, the four required roles still resolve, the artifact still installs carrying that label, and the exit status is unchanged

#### Scenario: A non-string or empty variant value is absent rather than an error

- **WHEN** a configuration file maps a role's variant key to a non-string value or to a whitespace-only string
- **THEN** that variant is treated as unset, no variant diagnostic is produced, and the role's model resolves normally

### Requirement: Resolved models are activated for the whole orchestrator process

When the orchestrator constructs a plan configuration, it SHALL resolve every role against that configuration's adapter and SHALL export the resolved values as the corresponding `OPSX_<ROLE>_MODEL` environment variables for the remainder of the process.

The four required roles SHALL always be exported. An optional role SHALL be exported when it resolves and SHALL be left unset when it does not, so that an unset optional role remains distinguishable from one configured to an empty value.

Activation SHALL occur for every path that constructs a plan configuration, including plan-manifest loading and single-change execution.

The exported values SHALL remain in effect for the whole process rather than being scoped to individual subprocess invocations, so that consumers running after a stage completes observe the same values the stage was dispatched with. A value that the orchestrator deliberately re-sets between stage dispatches SHALL be exempt from this, provided it is re-set deterministically before each dispatch that reads it.

#### Scenario: Stage dispatch receives the adapter-specific model

- **WHEN** a plan whose adapter is `claude-code` is loaded and a stage invoke references `$OPSX_IMPLEMENTER_MODEL`
- **THEN** the dispatched command receives the value resolved for the `claude-code` adapter

#### Scenario: Post-stage consumers observe the same values

- **WHEN** a stage completes and telemetry attribution re-expands the stage invoke string to recover the model identity
- **THEN** the resolved model values are still present in the environment and attribution reports the adapter-specific model

#### Scenario: Single-change execution activates models

- **WHEN** an operator runs a single change without a plan manifest
- **THEN** the synthesized configuration resolves and activates models the same way a manifest-backed run does

#### Scenario: Resolved optional role is exported

- **WHEN** a plan is loaded for an adapter whose `implementer_escalation` role resolves
- **THEN** `OPSX_IMPLEMENTER_ESCALATION_MODEL` is exported with that value for the remainder of the process

#### Scenario: Unresolved optional role is left unset

- **WHEN** a plan is loaded for an adapter whose `implementer_escalation` role does not resolve
- **THEN** `OPSX_IMPLEMENTER_ESCALATION_MODEL` is not exported and activation succeeds

### Requirement: Unresolved roles fail closed before dispatch

When a required role is unresolved, the orchestrator SHALL fail with an error naming the unresolved role and SHALL NOT dispatch a worker with an empty or defaulted model.

An unresolved optional role SHALL NOT by itself block a run. When a configuration setting elsewhere depends on an optional role, that setting SHALL be responsible for failing closed on the role's absence.

#### Scenario: Unresolved role blocks the run

- **WHEN** a plan is loaded and the `reviewer` role cannot be resolved for its adapter
- **THEN** the orchestrator reports the unresolved role and does not dispatch a review worker

#### Scenario: Unresolved optional role alone does not block the run

- **WHEN** a plan is loaded, all four required roles resolve, the `implementer_escalation` role does not resolve, and no configuration setting depends on it
- **THEN** the run proceeds and no unresolved-role error is raised

### Requirement: Adapter installers resolve models through the resolver

Adapter installers that bake a model value into installed artifacts SHALL obtain that value from the non-runner model-configuration entry point for the adapter being installed, rather than reading `OPSX_*_MODEL` environment variables directly and rather than invoking the deterministic `opsx-plan` runtime.

Installers SHALL reach that entry point through the controller source tree rather than requiring any executable to be installed on `PATH`, so that installing one adapter does not depend on another adapter having been installed first.

Installers SHALL resolve and validate models before the first install write, so that a configuration failure leaves no partially installed adapter payload behind.

When no configuration file exists and the ambient environment supplies all four required `OPSX_<ROLE>_MODEL` values, the entry point SHALL seed the user-global configuration file with exactly the four required roles and their resolved variants, and installation SHALL proceed. This is the only circumstance in which an installer causes a configuration file to be written.

When a required role is unresolved — because no configuration file exists and the environment is incomplete, or because an existing configuration file does not define it — the installer SHALL exit non-zero with guidance naming the unresolved role and the configuration file to edit, SHALL leave the existing configuration file byte-identical, and SHALL NOT install artifacts carrying an empty model value.

When a present configuration file cannot be read or cannot be parsed as TOML, the installer SHALL likewise exit non-zero with a diagnostic naming that file, and SHALL leave the configuration file and the install destination byte-identical.

A fail-closed install SHALL leave the entire install destination tree unchanged — every file it would have written, not only the agent artifacts — and SHALL create no artifact that did not already exist there.

#### Scenario: Installer bakes the adapter-specific model

- **WHEN** an operator installs an adapter whose configuration file entry differs from the ambient environment
- **THEN** the installed artifacts carry the configuration file value

#### Scenario: Installer does not require the orchestrator on PATH

- **WHEN** an adapter installer runs on a machine where `opsx-plan` is not on `PATH`
- **THEN** the installer still resolves models successfully from the controller source tree

#### Scenario: Installer fails closed on unresolved roles

- **WHEN** an adapter installer runs and a required role is unresolved
- **THEN** the installer exits non-zero naming the unresolved role and installs no artifact containing an empty model value

#### Scenario: A first run with no configuration seeds the four base roles

- **WHEN** an adapter installer runs with no configuration file at either location and all four `OPSX_<ROLE>_MODEL` values present
- **THEN** the user-global configuration file is created containing exactly the four required roles, installation completes, and no other role appears in the seeded file

#### Scenario: An existing incomplete configuration aborts before any install write

- **WHEN** an adapter installer runs with an existing configuration file that leaves a required role unresolved
- **THEN** the installer exits non-zero naming the role and the file, and the entire install destination tree is byte-for-byte identical to what it was before the run

#### Scenario: An unreadable or unparseable configuration aborts before any install write

- **WHEN** an adapter installer runs and a present configuration file cannot be read or cannot be parsed as TOML
- **THEN** the installer exits non-zero naming the file, and neither the configuration file nor the install destination tree is modified

#### Scenario: A base-role change flows through to the rendered artifact

- **WHEN** an operator changes a required role's model or variant in the configuration file and reruns an installer
- **THEN** the installed agent artifact carries the new model and variant for that role, because the configuration file outranks the ambient environment variable the first run was seeded from

### Requirement: Model configuration resolves without the deterministic runner

The system SHALL provide a model-configuration entry point, distinct in name from the deterministic `opsx-plan` runtime, that resolves and validates the four required roles for one adapter with no plan, no manifest, and no deterministic-runtime dependency.

The entry point SHALL accept exactly one adapter selector and no other option, and SHALL take its resolution from the retained model-configuration package rather than from a second implementation of the precedence ladder. It SHALL depend only on the standard library and that retained package, and SHALL NOT import, invoke, or embed the deterministic runtime.

On success the entry point SHALL emit shell-evaluable `export` statements for the four required roles and for every resolved variant, and SHALL emit an export for a resolved unsupported role only so that an existing supervised installation keeps rendering identically.

The entry point SHALL NOT read a plan document, dispatch anything, spawn a subprocess, open a network connection, or keep state between runs.

It SHALL fail with the configuration-failure status only for an unresolved required role, an incomplete environment with no configuration file, or a present configuration file that it cannot read or parse. Identifier-syntax findings and variant labels outside the advisory documented set SHALL be reported and SHALL NOT change its exit status.

When it seeds, it SHALL create exactly one file — the user-global configuration path — and SHALL write nothing inside the controller source tree.

#### Scenario: A complete environment with no file seeds and resolves

- **WHEN** the entry point runs for an adapter, no configuration file exists at either location, and all four `OPSX_<ROLE>_MODEL` values are present
- **THEN** it creates the user-global configuration file containing exactly the four required roles and any supplied `OPSX_<ROLE>_VARIANT` values, emits the four exports, and exits zero

#### Scenario: An incomplete environment with no file fails closed

- **WHEN** the entry point runs for an adapter, no configuration file exists at either location, and one or more `OPSX_<ROLE>_MODEL` values are missing or empty
- **THEN** it exits non-zero, writes no file, and names every missing `OPSX_<ROLE>_MODEL` variable in its diagnostic

#### Scenario: An existing four-role configuration resolves unchanged

- **WHEN** the entry point runs for an adapter and an existing configuration file resolves all four required roles
- **THEN** it emits the same exports the retained resolver produces for that file and environment, and the file's bytes and modification time are unchanged

#### Scenario: An existing incomplete configuration fails closed and is left byte-identical

- **WHEN** the entry point runs for an adapter and an existing configuration file leaves a required role unresolved
- **THEN** it exits non-zero naming the unresolved role and the file that must define it, writes nothing, and the file's bytes are unchanged

#### Scenario: Unsupported keys are read and do not reject the file

- **WHEN** the entry point runs against a configuration file that defines an escalation role, a supervised role, or an `[allowlist]` table alongside the four required roles
- **THEN** it resolves and exits zero, and no diagnostic rejects the file for carrying those keys

#### Scenario: Usage errors are distinguished from configuration failures

- **WHEN** the entry point is invoked with no adapter selector or with an unknown option
- **THEN** it exits with a distinct usage status rather than the configuration-failure status, and prints no export statements

#### Scenario: An unreadable configuration file fails closed naming the file

- **WHEN** the entry point runs and a present configuration file exists but cannot be read
- **THEN** it exits with the configuration-failure status, names that file in its diagnostic, prints no complete export set, writes nothing, and leaves the file's bytes unchanged

#### Scenario: An unparseable configuration file fails closed naming the file

- **WHEN** the entry point runs and a present configuration file is not valid TOML, or is not valid UTF-8
- **THEN** it exits with the configuration-failure status, names that file in its diagnostic, prints no complete export set, and writes nothing

#### Scenario: A TOML-valid but structurally wrong configuration fails closed as unresolved

- **WHEN** the entry point runs and a present configuration file parses but maps a required role to a non-string, or declares the adapter table as something other than a table
- **THEN** the affected role is reported as unresolved with the consulted file named, the exit status is the configuration-failure status, and the file is not modified

#### Scenario: A seeding run writes exactly one file and nothing in the repository

- **WHEN** the entry point seeds because no configuration file exists and the environment is complete
- **THEN** exactly one regular file — the user-global configuration path — is created, no path inside the repository under test is created or modified, and no backup, log, or lock file appears

#### Scenario: A seeded configuration outranks a later environment change

- **WHEN** a configuration file was seeded on an earlier run and a later run exports a different `OPSX_<ROLE>_MODEL` for a role the file defines
- **THEN** resolution returns the configuration file's value and reports the file as its source, so a change to an installed role requires editing the file

### Requirement: Model selection is stored per adapter and per role for the native roles

The system SHALL store model selection in a TOML configuration file keyed by
adapter and by role, where the required roles are the four native roles
`controller`, `implementer`, `reviewer`, and `archiver`.

The file SHALL support an `[adapters.<adapter>]` table per adapter carrying zero
or more role keys, and a `[defaults]` table carrying role keys that apply to every
adapter that does not override them.

The escalation and supervised role keys — `implementer_escalation`, `supervisor`,
`supervised_author`, `acceptance_reviewer`, `fixer`, and `verifier` — SHALL NOT be
part of the supported configuration surface: they SHALL NOT be required, SHALL NOT
be seeded by the installer-facing entry point, SHALL NOT be validated by it, and
SHALL NOT be presented as supported in the sample configuration file.

A configuration file that defines any of those keys, or an `[allowlist]` table,
SHALL remain readable: resolution SHALL return a value for such a key through the
same tables and key names as a required role, SHALL NOT reject the file for
defining it, and SHALL NOT raise for one that is unset. A configuration that
defines none of them SHALL resolve and dispatch exactly as before.

Optional and retired roles SHALL use the retained resolution machinery
generically and only generically: a resolved optional role SHALL be exported as
its `OPSX_<ROLE>_MODEL` variable and an unresolved one SHALL be left explicitly
unset, so an existing configuration keeps rendering identically. No requirement
SHALL oblige an operator surface to list such a role, and no dispatch SHALL
consume one.

The primary configuration location SHALL be `~/.config/opsx-controller/models.toml`.
A repository-local `<repo>/.opsx-plan/models.toml` SHALL be honored as a
machine-local override when present.

#### Scenario: Distinct adapters resolve distinct identifiers for the same role

- **WHEN** a configuration file sets `[adapters.opencode].implementer` to a
  provider-prefixed identifier and `[adapters.claude-code].implementer` to a bare
  Anthropic alias
- **THEN** resolving the `implementer` role for `opencode` returns the
  provider-prefixed identifier and resolving it for `claude-code` returns the
  bare alias, with no operator action between the two

#### Scenario: Adapter table overrides the defaults table

- **WHEN** `[defaults].reviewer` and `[adapters.claude-code].reviewer` are both
  set and the `reviewer` role is resolved for `claude-code`
- **THEN** resolution returns the `[adapters.claude-code]` value

#### Scenario: Defaults table covers an adapter with no override

- **WHEN** `[defaults].archiver` is set, `[adapters.opencode]` declares no
  `archiver` key, and the `archiver` role is resolved for `opencode`
- **THEN** resolution returns the `[defaults]` value

#### Scenario: The required role set is the four native roles

- **WHEN** a configuration file defines `controller`, `implementer`, `reviewer`,
  and `archiver` for an adapter and no other role key
- **THEN** resolution reports all four required roles resolved and reports no
  additional role as required

#### Scenario: An unsupported role key is readable and does not reject the file

- **WHEN** a configuration file defines `implementer_escalation`,
  `acceptance_reviewer`, and an `[allowlist]` table for an adapter
- **THEN** resolution returns those values and does not reject the file, and the
  four required roles resolve unaffected

#### Scenario: Unset optional role is not an error

- **WHEN** no configuration file or environment variable supplies
  `implementer_escalation` and models are resolved for an adapter
- **THEN** resolution reports that role as unresolved and reports the four
  required roles normally, without raising

#### Scenario: A resolved retired role is exported generically

- **WHEN** a configuration file sets `[adapters.opencode].acceptance_reviewer` and
  the entry point runs for `opencode`
- **THEN** `OPSX_ACCEPTANCE_REVIEWER_MODEL` is exported with that value, and no
  requirement treats the role as supported, required, or validated
