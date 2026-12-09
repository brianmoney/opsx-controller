# claude-code-plan-authoring Specification

## Purpose
TBD - created by archiving change add-claude-code-plan-authoring. Update Purpose after archive.

## Requirements

### Requirement: Claude Code can author one implementation-plan document

The Claude Code adapter SHALL provide `/opsx-plan <planning request>` as the
authoring surface for exactly one phased OpenSpec implementation-plan Markdown
document.

The skill SHALL reject an empty planning request and SHALL delegate authoring
to an explicitly named `opsx-plan-author` agent. It SHALL NOT delegate to a
generic `build` agent or expose a second `/opsx-author` command.

#### Scenario: Valid request delegates to the dedicated author

- **WHEN** an operator invokes `/opsx-plan` with a non-empty planning request
- **THEN** the skill passes the complete request to `opsx-plan-author` and
  returns that agent's authoring result

#### Scenario: Empty request is rejected

- **WHEN** an operator invokes `/opsx-plan` without a planning request
- **THEN** the skill reports the required command syntax and does not author a
  plan document

### Requirement: Claude-authored plans follow the shared machine-read convention

Before writing a document, the authoring agent SHALL read the installed
`plan-authoring.md` reference from the project controller support directory,
falling back to the global controller support directory, in addition to
available `CLAUDE.md` and `AGENTS.md` guidance, source material referenced by
the request, existing capabilities, and active and archived OpenSpec change
IDs.

Unless the request supplies a path, the agent SHALL write to
`docs/plans/<kebab-case-topic>-plan.md`. It SHALL refuse to overwrite an
existing document unless the request explicitly asks to replace or revise it.

The authored document SHALL include the required frontmatter, purpose, the
required `## Capability Ownership` section with its disposition table optional,
phase and change structure, dependency syntax, scope boundaries, success
parameters, recommended sequence, completion criteria, and explicit non-goals
recognized by the read-only structural validator. The agent SHALL re-scan every
dependency paragraph before reporting success.

#### Scenario: Existing plan is protected

- **WHEN** the resolved output path already exists and the request does not
  explicitly ask to replace or revise it
- **THEN** the agent reports the conflict and leaves the existing document
  unchanged

#### Scenario: Dependency syntax is checked before success

- **WHEN** the agent authors a plan containing change dependencies
- **THEN** it re-scans each `**Depends on:**` paragraph so only intended
  backticked change IDs and phase references create dependency edges

#### Scenario: A plan proposing no capability still declares ownership

- **WHEN** the agent authors a plan that introduces no new capability
- **THEN** the document still carries `## Capability Ownership`, its disposition
  table is optional, and the agent does not omit the section

### Requirement: Claude authoring reports validation truthfully

The authoring agent SHALL run the read-only structural validator over the
authored document before reporting success: `opsx-validate <doc>` when the entry
point resolves on `PATH`, otherwise `scripts/opsx-validate <doc>` from a
repository checkout.

When the validator runs, the agent SHALL correct the plan structure, dependency,
gate, acceptance, or split defect each diagnostic names and re-run it until it
exits zero, or report any remaining diagnostic as an authoring defect. When no
entry point resolves, the agent SHALL report that the Markdown document was
authored but not validated and name the missing entry point.

The adapter SHALL NOT require a compile adapter, a compile client, or a
controller model for authoring, SHALL NOT claim that Markdown authoring is TOML
compilation, and SHALL NOT tell the operator that a compile step is required.

#### Scenario: Validator self-check passes

- **WHEN** the validator entry point resolves and the authored document has no
  diagnostic
- **THEN** the agent reports the authored document as validated only after the
  validator exits zero

#### Scenario: Claude-only authoring is not represented as compilation

- **WHEN** a Claude-only environment lacks a resolvable validator entry point
- **THEN** the agent reports the authored Markdown path and that validation was
  not performed, names the missing entry point, and does not claim compilation

#### Scenario: Authoring needs no compile adapter

- **WHEN** no `opsx-plan` executable and no Claude Code controller model exist in
  the environment
- **THEN** authoring and the validator self-check still complete, and the agent
  reports no missing compile prerequisite

### Requirement: Claude authoring packaging ships no execution executable

The standalone Claude adapter SHALL package the `opsx-plan` skill and
`opsx-plan-author` agent. The standalone Claude plugin SHALL package equivalent
artifacts and expose `/opsx-controller:opsx-plan <planning request>` with
namespaced agent delegation. These surfaces SHALL defer plan conventions to the
installed shared reference and SHALL direct per-change propose, apply, archive, and
verify work to upstream OpenSpec.

These surfaces SHALL NOT teach, advertise, or require a deterministic execution
executable: they SHALL name no `opsx-plan`, `opsx-run`, or `opsx-watch-plan`
command, and SHALL NOT teach the deleted `opsx-drive` workflow. A Claude install
SHALL deploy no executable and no execution agent.

#### Scenario: Plugin exposes the namespaced authoring command

- **WHEN** Claude Code loads `plugins/opsx-controller` through `--plugin-dir`
- **THEN** the plugin exposes `/opsx-controller:opsx-plan` and delegates its
  authoring request to the plugin-scoped `opsx-plan-author` agent

#### Scenario: Guidance defers per-change work upstream

- **WHEN** an operator asks a Claude plan-authoring surface how to create or
  execute an individual change
- **THEN** it points to upstream OpenSpec per-change commands and reserves the
  controller for plan authoring, naming no plan-run or single-change executable

#### Scenario: A global Claude install deploys no executable

- **WHEN** an operator installs the Claude adapter globally
- **THEN** no `opsx-plan`, `opsx-run`, or `opsx-watch-plan` executable exists at
  the shared user-level executable location, and the installed surface is the
  authoring skill, the `opsx-plan-author` agent, the support README, and the
  `plan-authoring.md` reference
