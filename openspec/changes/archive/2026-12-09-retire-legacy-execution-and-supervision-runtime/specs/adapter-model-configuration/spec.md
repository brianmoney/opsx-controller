## REMOVED Requirements

### Requirement: Model selection is stored per adapter and per role

**Reason**: This requirement's supported role surface, its optional-role
activation clause, and two of its scenarios are written against surfaces this
change deletes: it names the supervised allowlist as a live requirement, it
requires `opsx-plan models show` and `opsx-plan models env` to include and export
optional roles, and it activates optional roles when a plan is loaded for the
deterministic runner. The CLI and the runner are gone, so those clauses have no
subject. The retained behavior is restated in the added requirement below.

**Migration**: `~/.config/opsx-controller/models.toml` and a repository-local
`.opsx-plan/models.toml` keep their tables and key names. Configure the four
native roles; a file that still defines an escalation, supervised, or
`[allowlist]` key remains readable and resolves that key generically. Inspect
resolution with `scripts/opsx-models` (or the installer's own report), not with
`opsx-plan models`.

### Requirement: Operators can inspect and seed model configuration

**Reason**: This requirement defines the `opsx-plan models show`, `opsx-plan
models env`, and `opsx-plan models init` subcommands. `orchestrator/opsx-plan.py`
and `lib/orchestrator/cmd_models.py` are deleted by this change, so no
`opsx-plan models` surface exists to inspect a role, print exports, or seed a
file.

**Migration**: The non-runner model-configuration entry point
(`scripts/opsx-models`, backed by `scripts/models_config.py`) already resolves and
validates the four required roles for one adapter with no plan and no runtime
dependency; it is the inspection and seeding surface, and it is covered by
`shared-orchestrator-installation` and by this capability's retained
"Model configuration resolves without the deterministic runner" requirement.

### Requirement: The inexpensive allowlist is operator-maintained model configuration

**Reason**: The allowlist exists to police which model a supervised dispatch may
run. This change deletes the supervised runtime and the supervised roles with
`lib/supervisor`, so nothing evaluates an allowlist against a dispatch and no
requirement can be satisfied by keeping one.

**Migration**: None. Remove an `[allowlist]` table if you wish; leaving it in place
does not make a configuration unsupported and does not fail resolution, and no
install, dispatch, or validation step consults it.

### Requirement: Supervised model-policy checks fail closed without an allowlisted model

**Reason**: This requirement defines the supervised dispatch role set, the
allowlist membership check, the role-pin comparison, and the supervisor exemption.
The supervised dispatch roles are gone with `lib/supervisor`, so there is no
dispatch for a model-policy check to guard and no role set for it to enumerate.

**Migration**: None. The native route has no supervised dispatch and no model
policy check. Identifier-syntax validation of resolved roles, which this
capability keeps, is the only model check that still runs.

### Requirement: Operators can inspect the effective allowlist and supervised role membership

**Reason**: This requirement is the `opsx-plan models show` presentation of the
effective allowlist and of each supervised dispatch role's membership. Both the
command and the supervised role set are deleted by this change, so nothing has an
allowlist or a membership to report.

**Migration**: None. No operator surface reports an allowlist or supervised role
membership; the model-configuration entry point reports the four native roles and
their resolution source.

### Requirement: The supervised author override is explicit and leaves the legacy compile role unchanged

**Reason**: This requirement routes a supervised job's create-stage model to the
`supervised_author` role and distinguishes it from the `controller` role used for
non-supervised compilation. Supervised jobs are deleted with `lib/supervisor` and
compilation is deleted with the compiler, so neither role assignment has a
consumer.

**Migration**: None. A `supervised_author` key left in a configuration file
remains readable and resolves generically; no dispatch consumes it.

### Requirement: Supervised budget pricing binds each role to its pinned model identity

**Reason**: This requirement prices a supervised dispatch from its job's
`model_selection.roles` pin so a budget reservation is exact. Supervised jobs,
their pins, and the reservation boundary are deleted with `lib/supervisor`, so no
pricing decision depends on a role pin.

**Migration**: None. `lib/pricing/` keeps the catalog and loader and prices
nothing at run time; the offline aggregation reads a cost figure a stored record
already carries.

## ADDED Requirements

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
