# dsh-opsx-modes Specification

## Purpose

Defines the selectable DeepSeek Harness (DSH) OPSX modes: the OPSX Orchestrator
conductor, its worker presets, their tool and model boundaries, and how the
generated mode bundle is installed and activated.

## Requirements

### Requirement: The OPSX Orchestrator mode is selectable

The installed DSH preset bundle SHALL declare an agent preset with id
`opsx-orchestrator` and display name `OPSX Orchestrator`. Selecting that mode
SHALL compose the session with the canonical orchestrator body as its persona,
so the session conducts a named Markdown plan or an already-authored change.

#### Scenario: Operator selects the mode

- **WHEN** the bundle is active in a DSH profile and a user selects the
  `OPSX Orchestrator` mode for a new session
- **THEN** the session exposes the orchestrator persona and the mode is offered
  by the DSH mode picker

### Requirement: The orchestrator mode has no mutation or shell tool

The `opsx-orchestrator` preset SHALL expose file reading, file search, user
questions, the installed OPSX skill, model discovery, and role delegation only.
It SHALL NOT expose file writing, editing, shell execution, workflow
execution, or plugin management.

#### Scenario: Orchestrator cannot edit or run a shell

- **WHEN** a session in `opsx-orchestrator` attempts a file mutation or shell
  command, including one inherited from the host profile
- **THEN** the mode's tool guard denies the call before execution
- **AND** the inherited host tool is not offered in the session's tool list

### Requirement: The orchestrator delegates to installed OPSX worker presets

The `opsx-orchestrator` preset SHALL expose one spawn delegation tool per
worker preset: `opsx-change-writer`, `opsx-review`, `opsx-integration-auditor`,
`opsx-repo-hygiene`, `opsx-split-materializer`, `opsx-implementer`,
`opsx-archiver`, and `opsx-explore`. Each tool SHALL fix its child preset, and
the orchestrator preset SHALL NOT be an allowed child.

#### Scenario: Role dispatch selects the fixed child preset

- **WHEN** the orchestrator calls the delegation tool named for a worker role
- **THEN** the child starts with that role's preset and no tool can start a
  child in the orchestrator preset

### Requirement: The explore scout preset is read-only and DSH-only

The DSH distribution SHALL render the canonical body
`core/phase-agents/explore.md` to preset `opsx-explore`. Its capabilities and
tool boundary SHALL match the read-only workers, its route SHALL be chosen
per dispatch under the read-only role class like every other worker, and
OpenCode SHALL install no `opsx-explore` agent.

#### Scenario: Explore scout is available only in DSH

- **WHEN** the generated DSH bundle and OpenCode agent inventory are inspected
- **THEN** the bundle contains the `opsx-explore` preset rendered from the
  canonical explore body, and the OpenCode agent directory contains no
  `opsx-explore.md`

### Requirement: Worker modes have scoped capabilities and cannot delegate

Writer presets (`opsx-change-writer`, `opsx-implementer`, `opsx-archiver`,
`opsx-repo-hygiene`, `opsx-split-materializer`) SHALL expose file reading,
search, writing, editing, and shell tools. Read-only presets (`opsx-review`,
`opsx-integration-auditor`, `opsx-explore`) SHALL expose file reading, search,
and read-only shell inspection. No worker preset SHALL expose delegation or
user-question tools.

#### Scenario: Workers cannot delegate

- **WHEN** a worker session attempts to start a subagent
- **THEN** no delegation tool is available and the mode's guard denies an
  inherited delegation tool

### Requirement: Read-only shell access is enforced at runtime

For `opsx-orchestrator`, `opsx-review`, `opsx-integration-auditor`, and
`opsx-explore`, the mode guard SHALL deny shell commands that mutate files,
the index, branches, or retained evidence, including mutating `git`
subcommands, file mutation commands, interpreter wrappers, and shell
redirections. A denial SHALL return a tool error and SHALL NOT execute the
command.

#### Scenario: Mutating shell command is refused

- **WHEN** a read-only mode's session calls the shell tool with a command that
  writes a file or rewrites history
- **THEN** the guard denies the call and reports the denial as the tool result

### Requirement: Worker dispatches name an explicit authorized route

Each delegation call SHALL pass an explicit authorized `provider` and
`model` chosen at dispatch time; omission is forbidden because it silently
inherits the orchestrator session's route. No worker model SHALL be baked
into the delegation tools (`agentOptions` absent), and `[adapters.dsh]`
role models SHALL NOT be read by the DSH installer. The
`opsx-orchestrator` session SHALL keep the model the operator selects in
DSH.

#### Scenario: Route-less delegation is denied

- **WHEN** the orchestrator calls `delegate_implementer` without
  `provider` and `model`
- **THEN** the guard denies the call and names live discovery
  (`list_subagent_models`) and the skill/policy as the retry path, and no
  child starts on the orchestrator's route

#### Scenario: Explicit authorized route dispatches

- **WHEN** the orchestrator calls `delegate_review` with an explicit
  authorized `provider` and `model` from the live catalog
- **THEN** the guard allows the call and the child runs on that route

### Requirement: Inherited host-profile tools are hidden from OPSX presets

Each OPSX preset SHALL install a preset-scoped tool restriction masking inherited
global registrations outside the mode's allowlist from itself and its
descendants. It SHALL keep preset-local and allowlisted registrations visible,
never name `run_code`, and refresh when host registrations change.

#### Scenario: Host tools are hidden from request headers

- **WHEN** a host-profile tool such as a browser, memory, notebook, studio, or
  task-board tool is registered globally
- **THEN** it does not appear in the tool definitions offered to an OPSX preset
  or to a worker delegated from the orchestrator when the mode's allowlist does
  not admit it
- **AND** the preset's own read, search, write, shell, delegation, and skill
  tools remain available

#### Scenario: A host tool registered after the preset starts is hidden

- **WHEN** the host registers a new global tool after the preset plugin has
  mounted
- **THEN** the guard re-applies its restriction on the `tools/change` event and
  the new host tool is hidden from the next model step

### Requirement: Read-only command guidance matches the enforced allowlist

Read-only prompts and dispatch guidance SHALL name only commands the DSH
read-only allowlist permits. A check needing a refused form SHALL be
`unqualified` with its exact qualifying command, never passed; writer guidance
SHALL name an absolute interpreter path instead of a non-persistent `source`
preamble.

#### Scenario: Read-only prompt uses only permitted commands

- **WHEN** the review, integration-auditor, or explore prompt is inspected
- **THEN** every named shell example is a git read verb, an openspec read verb,
  or an allowed `grep`/`rg`/`ls`/`find`/`cat`/`head`/`tail`/`wc`/`stat`/`file`/
  `pwd` command
- **AND** any check needing a test run or other refused form is explicitly
  recorded `unqualified`, never `passed`

#### Scenario: The scout prompt names one safe command per call

- **WHEN** the explore prompt or an orchestrator dispatch to it is inspected
- **THEN** it asks for one simple command per call, uses
  `git rev-parse --abbrev-ref HEAD` or `git status --porcelain=v2 --branch`
  for the branch, and never asks for `git branch` or a batched probe
- **AND** a read-only refusal names an allowed retry form or a read tool, plus
  the exact denied command for the operator

### Requirement: Mode guard, preset rows, and PTC executor stay aligned

Preset rows, the mode allowlist, and PTC executor selection SHALL be checked
together in tests: PTC presets allow `run_code` and native presets deny it, each
preset-local tool row has an allowlist entry, and `list_subagent_models` has one
`modelDiscovery: true` owner.

#### Scenario: Drift between rows and guard fails a static check

- **WHEN** a preset mounts `tool-executor-ptc` while its guard denies
  `run_code`, or a preset row is added without its allowlist entry
- **THEN** the bundle tests fail before a live session can misbehave

### Requirement: A stale running host fails verification and is reported

Because DSH recomposes preset rows live but reloads a preset plugin's module
code only on restart, the installer SHALL warn when the selected profile's
running host started before the installed bundle changed, and `--verify` SHALL
fail with `restart required`. Installation and verification SHALL NOT restart
DSH or write to `$DSH_HOME/profiles`.

#### Scenario: Verify detects a stale host

- **WHEN** a DSH host serving the selected profile started before the installed
  `opsx-modes` bundle changed
- **THEN** `--verify` exits nonzero naming `restart required`, the host PID, its
  start time, and the bundle change time
- **AND** the diagnostic says preset rows reload live while the guard module
  needs a host restart

### Requirement: Route choice follows the skill and policy rules

Route selection SHALL follow the `opsx-subagent-orchestration` skill and
the `sub-agent-models.md` policy, which ranks routes on two separate axes:
capability tier (a dispatch SHALL NOT go below the role's required tier,
however cheap) and cost preference within a tier (DSH exposes no prices,
so the policy file is the operator-maintained ranking, applied to the
live catalog). Review SHALL prefer a different model family from the
writer's route; three plans of the same model are one family.

#### Scenario: Policy picks the route, not a pinned name

- **WHEN** the authorized catalog changes between runs
- **THEN** the same policy rules select the new routes with no installer
  edit; only tier or preference changes need a policy-file edit

#### Scenario: Free but below tier is still refused

- **WHEN** the only free route is below the writer role's required tier
- **THEN** the dispatch uses a paid route within tier rather than the free
  below-tier route

### Requirement: Capability failure escalates the route

When the same blocker survives two corrective rounds, the worker SHALL
move to the strongest authorized route. The mode guard SHALL deny a
delegation call in the orchestrator mode that lacks a non-empty
`provider` or `model`. Omitting `reasoning_effort` on an explicit route
MAY use that model's default effort.

#### Scenario: Escalation after two corrective rounds

- **WHEN** an implementer hits the same blocker twice
- **THEN** the next dispatch names the strongest authorized route with an
  explicit effort

### Requirement: The sub-agent model policy is seeded once and never overwritten

The installer SHALL deploy `sub-agent-models.md` (selection rules by role
class) into the scope's support directory on first install, SHALL NOT
overwrite an existing file on reinstall, and `--verify` SHALL require its
presence without flagging operator edits as drift. A project
`.opsx-controller/dsh/sub-agent-models.md` MAY override the user policy.

#### Scenario: Operator policy edits survive reinstall

- **WHEN** the operator edits the support `sub-agent-models.md` and
  reinstalls
- **THEN** the edited policy is retained verbatim and `--verify` still
  passes

### Requirement: The installer deploys the bundle without editing DSH profiles

The DSH installer SHALL deploy the generated mode bundle, including its
package manifest, patch, guard module, and support docs, into the scope's DSH
support directory and SHALL NOT modify a DSH profile manifest or profile patch.
The operator SHALL activate the bundle through DSH's own profile plugin
mechanism.

#### Scenario: Install leaves profile configuration untouched

- **WHEN** an operator runs the DSH installer globally or into a project
- **THEN** the bundle directory is installed under the DSH support directory
  and no file under `$DSH_HOME/profiles` is changed

#### Scenario: Install repairs a stale or duplicated bundle link warning

- **WHEN** another DSH profile resolves `@local/opsx-modes` to a different copy
  or an unreferenced bundle link exists beside an installed package
- **THEN** the installer reports the mismatch and `--verify` fails naming the
  profile and both resolved paths

### Requirement: Documentation names the mode and its invocation

The DSH adapter documentation SHALL state that a user selects the
`OPSX Orchestrator` mode, then supplies `PLAN: <path>` for a plan or
`START_CHANGE: <slug>` (or `CHANGE: <slug>` without `PLAN`) for an
already-authored change, and SHALL describe the worker roles and bundle
activation.

#### Scenario: Operator follows the DSH instructions

- **WHEN** an operator reads the DSH adapter documentation after installing
- **THEN** the document names the mode, the invocation fields, the worker
  roles, and how to activate the installed bundle
