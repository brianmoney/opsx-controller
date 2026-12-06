## Purpose

Define how `opsx-plan` drives OpenCode plan runs by directly dispatching
bounded implement, review, and archive phase workers per change, owning the
per-phase state and logs instead of delegating to a nested controller.

## Requirements

### Requirement: `opsx-plan` directly dispatches OpenCode phase workers

For plan runs where all three of `implement_invoke`, `review_invoke`, and
`archive_invoke` are configured, `opsx-plan` SHALL execute each ready accepted
change as a sequence of bounded implement, review, and archive worker
invocations instead of launching `/opsx-drive` as a nested controller. Direct
dispatch SHALL be determined by this configuration alone and SHALL NOT be
conditioned on adapter identity. The OpenCode adapter defaults supply all three
invokes, so OpenCode plan runs take this path without manifest changes.

The orchestrator SHALL reject a plan before dispatch when any direct stage
invoke is missing. The error SHALL name all three required keys so the operator
can correct the manifest without relying on a deprecated fallback.

The OpenCode adapter SHALL expose the supported plan-level command and worker
surfaces without installing the removed legacy commands or nested controller
agent. Direct dispatch SHALL remain independent of those removed surfaces.

The orchestrator SHALL:
- invoke at most one phase worker per subprocess
- construct the worker input for the active change, round, and phase
- persist plan-owned phase state before and after each worker run
- write stage-specific logs under `.opsx-plan/logs/`

#### Scenario: Ready change enters direct implement-review-archive flow
- **WHEN** a ready accepted change is selected in an OpenCode-backed plan run
- **THEN** `opsx-plan` dispatches implement, then review, then archive as separate worker invocations without calling `/opsx-drive`

#### Scenario: Incomplete direct configuration fails closed
- **WHEN** a ready accepted change is selected in a plan that configures fewer than all three stage invokes
- **THEN** `opsx-plan` refuses to dispatch and reports all three required keys in its configuration error

#### Scenario: Reinstall removes legacy OpenCode files

- **WHEN** an operator reinstalls the OpenCode adapter into a global or project
  destination that contains previously deployed legacy files
- **THEN** the installer removes the deprecated command files and nested
  controller agent while retaining supported commands and worker agents

### Requirement: OpenCode direct stage invokes select the stage model explicitly

The `opencode` adapter defaults for `implement_invoke`, `review_invoke`, and `archive_invoke` SHALL pass the stage model to the OpenCode CLI as an explicit `--model` argument referencing the corresponding `OPSX_*_MODEL` environment variable, in the same manner as the `claude-code` adapter defaults.

Because the orchestrator activates resolved models for the process before dispatch, the expanded argument SHALL carry the model resolved for the `opencode` adapter.

A model change SHALL take effect on the next direct-dispatch run without re-running the adapter installer.

Each default SHALL remain overridable in the plan `[plan]` table.

#### Scenario: Stage command carries the resolved model

- **WHEN** `opsx-plan` dispatches an implement stage under the `opencode` adapter using adapter defaults
- **THEN** the dispatched command includes `--model` set to the model resolved for the `opencode` adapter, and the stage log line shows the expanded command

#### Scenario: Model change applies without reinstalling

- **WHEN** an operator changes the `opencode` implementer model in the configuration file and starts a new direct-dispatch run without re-running the adapter installer
- **THEN** the implement stage is dispatched with the new model

#### Scenario: Explicit model argument drives telemetry attribution

- **WHEN** a direct OpenCode stage completes and telemetry recovers the model identity from the invocation
- **THEN** attribution uses the explicit `--model` argument rather than reading the installed agent frontmatter

### Requirement: `/opsx-drive` is deprecated in favor of direct dispatch

The OpenCode adapter SHALL NOT ship or install `/opsx-drive`, `/opsx-author`,
`/opsx-verify-auto`, `/opsx-archive-no-prompt`, or the nested
`opsx-controller` agent. `opsx-plan` SHALL NOT use `/opsx-drive` in its own
execution path. The supported plan-level `opsx-plan` command, `opsx-run`
executable, and phase worker agents SHALL remain available.

#### Scenario: Removed OpenCode files are absent

- **WHEN** the repository and a fresh adapter installation are inspected
- **THEN** none of the deprecated OpenCode command files or nested controller
  agent exists

#### Scenario: Supported OpenCode surfaces remain installed

- **WHEN** the OpenCode adapter is installed
- **THEN** `opsx-plan`, `opsx-run`, and the implementer, reviewer, and archiver
  worker surfaces remain available

### Requirement: Review failures loop inside `opsx-plan`

When the OpenCode review worker returns any non-zero `critical`, `warning`, or `note` finding count, `opsx-plan` SHALL treat the review as blocking, persist the returned fix prompt, increment the round when retry budget remains, and schedule the next implement worker run itself.

The orchestrator SHALL stop with a blocked or failed status when the retry budget is exhausted or when the no-progress ceiling is reached.

#### Scenario: Review finding triggers another implement round
- **WHEN** the review worker returns `verdict=fail` with a non-zero finding count and the change is below the round ceiling
- **THEN** `opsx-plan` records the fix prompt, advances the change back to implement, and launches a new implement worker run on the next dispatch

#### Scenario: Max rounds stops the change
- **WHEN** the review worker returns `verdict=fail` for a change already at the configured round ceiling
- **THEN** `opsx-plan` marks the change blocked or failed with a reason indicating the review retry budget was exhausted and does not launch another worker

### Requirement: Plan state is authoritative for resumed OpenCode plan execution

For OpenCode-backed direct execution, `.opsx-plan/<plan-name>.state.json` SHALL be the authoritative durable state for the active change's phase, round, latest fix prompt, review result, archive result, and last stage log.

`opsx-plan` SHALL be able to resume or reconcile an interrupted run from its own state and repository evidence without requiring `.opencode/opsx-controller/<change>.json` to exist or remain current.

#### Scenario: Interrupted review resumes from plan state
- **WHEN** an OpenCode-backed plan run is interrupted after implement completed and the persisted plan state says the change is in review
- **THEN** rerunning `opsx-plan` resumes the change from review using the stored plan state instead of invoking `/opsx-drive` recovery

### Requirement: Completion remains evidence-driven

`opsx-plan` SHALL mark an OpenCode-backed change done only after all of the following are true:
- the archive worker returns a machine-readable archived result for the current run
- `openspec/changes/<change>` no longer exists in the worktree
- a dated archive directory exists for the change
- an `archive(<change>):` commit is reachable from `HEAD`
- configured post-archive fast checks pass

The orchestrator SHALL NOT treat worker exit code or prose output alone as successful completion.

#### Scenario: Archive worker success without repository evidence does not complete the change
- **WHEN** the archive worker claims success but the change directory still exists or no archive commit is reachable
- **THEN** `opsx-plan` does not mark the change done and records the archive as failed or unverifiable

### Requirement: Single-change runner executes without a plan manifest

The OpenCode adapter SHALL provide an `opsx-run <change-id>` command surface that starts or resumes the direct implement, review, and archive worker loop for exactly one existing accepted OpenSpec change without requiring a plan TOML manifest.

The runner SHALL synthesize the minimal one-change orchestration configuration needed by the existing direct OpenCode execution path and SHALL persist durable state under `.opsx-plan/`.

The runner SHALL additionally serialize that synthesized configuration to a derived manifest under `.opsx-plan/plans/` before dispatching any worker, so that reporting surfaces can resolve the run. The derived manifest is an output of the run, not an input to it: the runner SHALL NOT require, read, or consult any operator-supplied manifest, and SHALL NOT fail a run because no authored manifest exists.

The runner SHALL write the derived manifest only after its input guards have passed, so a run that is refused for a missing, unauthored, or dirty-worktree reason leaves no manifest behind.

#### Scenario: Operator runs one existing change
- **WHEN** an operator invokes `opsx-run vault-gardening-suggestions` from a repository with an authored `openspec/changes/vault-gardening-suggestions/` change
- **THEN** the runner dispatches the OpenCode implementer, reviewer, and archiver workers through the direct OpenCode loop without reading a plan manifest

#### Scenario: Equivalent script subcommand is available
- **WHEN** an operator invokes the orchestrator script through `opsx-plan run-one vault-gardening-suggestions`
- **THEN** the orchestrator uses the same single-change execution behavior as `opsx-run vault-gardening-suggestions`

#### Scenario: Run emits a derived manifest for reporting
- **WHEN** an operator invokes `opsx-run vault-gardening-suggestions` and the run's input guards pass
- **THEN** the runner writes `.opsx-plan/plans/run-vault-gardening-suggestions.toml` describing the configuration it is about to execute, before dispatching the first worker

#### Scenario: Refused run leaves no derived manifest
- **WHEN** an operator invokes `opsx-run vault-gardening-suggestions` in a repository whose tracked worktree is dirty and tracked-clean enforcement is enabled
- **THEN** the runner exits with its existing error and `.opsx-plan/plans/run-vault-gardening-suggestions.toml` is not created

#### Scenario: Completion names the reporting commands
- **WHEN** a single-change run finishes
- **THEN** the runner prints the `opsx-plan report` and `opsx-plan dashboard` invocations that target the run it just completed

### Requirement: Single-change runner preserves direct loop gates

The single-change runner SHALL preserve the existing direct OpenCode review retry, no-progress, archive verification, and post-archive fast-check behavior used by OpenCode-backed plan execution.

The runner SHALL NOT mark the change done based only on worker process exit status or prose output.

#### Scenario: Review failure loops back to implementation
- **WHEN** the reviewer returns `verdict=fail` with any non-zero finding count and retry budget remains during an `opsx-run` execution
- **THEN** the runner records the fix prompt, increments the round, and dispatches the implementer again before another review attempt

#### Scenario: Clean review archives and verifies completion
- **WHEN** the reviewer returns `verdict=pass` with zero finding counts during an `opsx-run` execution
- **THEN** the runner dispatches the archiver and marks the change done only after archive worker output, repository archive evidence, archive commit evidence, and configured fast checks agree

### Requirement: Single-change runner fails closed for invalid inputs

The single-change runner SHALL accept exactly one change id and SHALL fail before worker dispatch if the change is missing, not authored, or if tracked files are dirty when tracked-clean enforcement is enabled.

The runner SHALL NOT create missing OpenSpec change artifacts.

#### Scenario: Missing change is rejected
- **WHEN** an operator invokes `opsx-run missing-change` and `openspec/changes/missing-change/` is absent or lacks required authored artifacts
- **THEN** the runner exits with a clear error and does not dispatch implementer, reviewer, or archiver workers

#### Scenario: Extra positional arguments are rejected
- **WHEN** an operator invokes `opsx-run first-change second-change`
- **THEN** the runner exits with a usage error and does not dispatch any worker

### Requirement: OpenCode direct workers avoid interactive guidance discovery

For OpenCode-backed direct execution, phase worker instructions and permissions SHALL keep worker startup non-interactive when optional repository guidance files are absent.

The OpenCode worker agent definitions SHALL:
- treat repo-root `AGENTS.md` as optional guidance
- continue when repo-root `AGENTS.md` does not exist
- forbid parent-directory or external-directory searches for missing repo guidance
- deny broad external-directory access by default
- preserve explicit access to installed OpenCode prompt files under `~/.config/opencode`

#### Scenario: Missing repo guidance does not request external access
- **WHEN** an OpenCode direct phase worker starts in a repository without `AGENTS.md`
- **THEN** the worker instructions require it to continue without searching parent directories or requesting broad external-directory permission

#### Scenario: Global prompt reads remain allowed
- **WHEN** an OpenCode direct phase worker needs to read installed global OpenCode prompts from `~/.config/opencode`
- **THEN** the worker permissions allow those reads without granting broad external-directory access

### Requirement: Permission-rejected worker transcripts are reported actionably

For OpenCode-backed direct execution, `opsx-plan` MUST distinguish worker
transcripts that ended before final JSON because of an OpenCode permission
rejection from generic malformed worker output.

When a stage log contains no parseable final JSON object and includes
permission-rejection markers, the orchestrator MUST mark the stage output
invalid with an error reason that identifies a permission denial before JSON
output.

The permission-rejection marker table MUST match the wording OpenCode actually
emits on each of its rejection paths, and MUST distinguish them:

- the **deny** path, where a configured rule forbids the call, which emits
  `The user has specified a rule which prevents you from using this specific
  tool call`;
- the **ask** path, where an unattended run auto-rejects an unanswerable
  prompt, which emits `permission requested`, `auto-rejecting`, and
  `The user rejected permission`.

The table MUST NOT contain a marker that is not attested in OpenCode's own
output. A marker that describes the controller's interpretation of a failure
rather than OpenCode's text MUST be removed, or retained only as an explicitly
labelled non-OpenCode alias.

The marker tables MUST be defined once and shared by every consumer, so that
`opsx-plan` and autopilot cannot disagree about what a denial looks like.

#### Scenario: A rule-denied shell command is reported as a permission denial
- **WHEN** a worker log has no final JSON object and contains
  `The user has specified a rule which prevents you from using this specific
  tool call`
- **THEN** `opsx-plan` records the stage as invalid output with a reason
  indicating that permission was denied before JSON output, and does not record
  the generic `expected a final JSON object line` reason

#### Scenario: External-directory prompt is auto-rejected
- **WHEN** a worker log has no final JSON object and contains an auto-rejected
  `external_directory` permission request
- **THEN** `opsx-plan` records the stage as invalid output with a reason
  indicating that permission was denied before JSON output

#### Scenario: A named permission denial is not retried
- **WHEN** a stage parse failure carries a permission-denial reason
- **THEN** `_is_retriable_invalid_output` reports it as non-retriable, so the
  stage is not re-attempted in place on a failure no retry can correct

#### Scenario: Every OpenCode-sourced marker is attested
- **WHEN** the marker tables are checked against an installed OpenCode binary
- **THEN** each marker attributed to OpenCode is present in that binary, and a
  marker that is absent fails the check rather than passing silently

#### Scenario: Marker tables cannot drift
- **WHEN** `opsx-plan` and autopilot resolve the permission-rejection or
  provider-failure markers
- **THEN** they resolve the same shared definition, and a test asserts their
  identity

#### Scenario: Valid final JSON remains authoritative
- **WHEN** a worker log contains noisy transcript lines and a valid final JSON
  object line
- **THEN** `opsx-plan` parses the JSON payload and does not report a
  permission-denial parse error

### Requirement: `opsx-plan` compiles markdown implementation plans

The orchestrator SHALL provide an `opsx-plan compile <source.md> -o <output.toml>` command that converts a markdown implementation-plan document into a TOML manifest accepted by the existing `opsx-plan` plan loader.

The compile command SHALL accept `--adapter <adapter>` and SHALL default to
`opencode` when the flag is omitted. It SHALL refuse to overwrite an existing
output path unless the operator passes `--force`.

#### Scenario: Operator compiles a markdown plan
- **WHEN** an operator runs `opsx-plan compile openspec/plans/example-plan.md -o openspec/plans/example-plan.toml`
- **THEN** the command creates a TOML manifest at the requested output path that can be loaded by `opsx-plan status` and `opsx-plan run`

#### Scenario: Existing output requires force
- **WHEN** the requested output file already exists and the operator does not pass `--force`
- **THEN** `opsx-plan compile` exits with a clear error and leaves the existing output file unchanged

### Requirement: Plan compilation invokes the selected adapter with its controller model

When the selected compile adapter is `opencode`, `opsx-plan compile` SHALL
invoke OpenCode and resolve the `controller` role against the `opencode`
adapter. If the selected adapter is `claude-code`, it SHALL invoke Claude Code
and resolve the role against the `claude-code` adapter.

If the `controller` role cannot be resolved for the selected adapter, the
command SHALL fail before invoking the client and explain that the selected
adapter's controller model must be configured.

#### Scenario: Controller model is passed to OpenCode
- **WHEN** the `controller` role resolves for the `opencode` adapter and an operator runs `opsx-plan compile` without `--adapter`
- **THEN** the spawned OpenCode command includes the resolved controller model for the transformation request

#### Scenario: Claude compilation uses the Claude controller model
- **WHEN** an operator runs `opsx-plan compile --adapter claude-code` and Claude and OpenCode have different controller models
- **THEN** the spawned Claude Code command uses only the controller model resolved for `claude-code`

#### Scenario: Missing controller model fails closed
- **WHEN** the `controller` role cannot be resolved for the selected adapter
- **THEN** `opsx-plan compile` exits with a configuration error before spawning that adapter's client

### Requirement: Compile prompts include source and adapter reference context

The compile command SHALL provide the selected client with a self-contained
prompt that includes the source markdown plan, the expected TOML manifest
shape, dependency and phase interpretation rules, current selected-adapter
defaults, a canonical markdown/TOML sample plan pair, and representative
repository plan references when available in the repository.

The canonical sample pair SHALL be included in every compile prompt and SHALL be listed before any repository plan references, so that prompt example quality does not depend on the contents of the repository being compiled against.

Repository plan discovery SHALL consider pairs directly under `openspec/plans/` and pairs under `openspec/plans/archived/`, preferring non-archived pairs. Discovery SHALL NOT descend into any other nested directory, and derived manifests under `.opsx-plan/plans/` SHALL NOT be offered as references.

When a repository contains no plan pairs of its own, the prompt SHALL omit the repository reference section entirely rather than stating that no pairs were found.

If the canonical sample pair cannot be located, the compile command SHALL proceed without it rather than failing, and SHALL NOT substitute a claim that no examples exist.

The prompt SHALL instruct the model to emit only the compiled TOML manifest and not to include prose outside the TOML payload.

#### Scenario: Prompt contains the canonical sample and schema guidance
- **WHEN** `opsx-plan compile` builds a prompt for a source markdown plan
- **THEN** the prompt includes the source plan content, manifest field guidance for `[plan]` and `[[changes]]`, dependency-resolution guidance, and the canonical sample plan markdown paired with its compiled TOML

#### Scenario: Canonical sample is present regardless of repository contents
- **WHEN** `opsx-plan compile` builds a prompt in a repository that contains no plan pairs at all
- **THEN** the canonical sample pair is still included, and the prompt contains no statement that example plans were unavailable

#### Scenario: Repository pairs supplement the canonical sample
- **WHEN** `opsx-plan compile` builds a prompt in a repository containing pairs under `openspec/plans/` and under `openspec/plans/archived/`
- **THEN** the canonical sample is listed first, followed by the non-archived repository pairs, followed by the archived pairs

#### Scenario: Archived-only repository still contributes real-world context
- **WHEN** `opsx-plan compile` builds a prompt in a repository whose only plan pairs live under `openspec/plans/archived/`
- **THEN** those archived pairs are included as repository references after the canonical sample

#### Scenario: Missing canonical sample degrades rather than fails
- **WHEN** `opsx-plan compile` builds a prompt and the canonical sample pair cannot be resolved from the installed runtime or the repository checkout
- **THEN** the command builds the prompt without the canonical section and the compile proceeds

#### Scenario: Prompt forbids prose output
- **WHEN** the prompt is sent to the selected compile client
- **THEN** it instructs the model to return TOML only so the result can be validated and written without manual cleanup

### Requirement: Compiled manifests are validated before write success

`opsx-plan compile` SHALL parse the generated TOML and validate it with the same plan-loading path used by `opsx-plan status` and `opsx-plan run` before reporting success.

If validation fails, the command SHALL exit with a clear error and SHALL NOT replace an existing output file.

#### Scenario: Valid generated TOML is written atomically
- **WHEN** the selected client returns TOML that parses successfully and passes the existing plan loader validation
- **THEN** `opsx-plan compile` writes the output manifest atomically and reports the output path

#### Scenario: Invalid generated TOML is rejected
- **WHEN** the selected client returns malformed TOML or a manifest with invalid dependency references
- **THEN** `opsx-plan compile` exits with a validation error and does not report the manifest as compiled

### Requirement: Supervised primary sessions are driven through the service-managed session bridge

For a registered supervised job executing under the OpenCode adapter, the
frontier primary session SHALL be created, prompted, looked up, and aborted
through the service-managed session bridge against the job's headless session
server; the primary SHALL NOT be executed as a one-shot `opencode run`
subprocess. Stage workers — implement, review, archive, and create — SHALL
continue to use the existing direct-dispatch path under the action journal.

#### Scenario: The primary uses the bridge while stages keep direct dispatch

- **WHEN** a supervised OpenCode job engages its primary session and then
  dispatches a stage worker
- **THEN** the primary session is a service-managed headless session driven
  through the session bridge, and the stage worker is dispatched through the
  existing direct path with no change to its invocation

### Requirement: Non-supervised OpenCode runs keep direct dispatch

An unregistered, non-supervised OpenCode run SHALL behave exactly as before:
one-shot direct dispatch for every stage, with no headless session server
started, no session bridge traffic, and no new runtime dependency.

#### Scenario: A legacy run is unchanged with the bridge installed

- **WHEN** an ordinary, unregistered plan run executes in a repository where
  the session bridge is installed
- **THEN** every stage dispatches exactly as before and no headless session
  server is started for the run

### Requirement: The OpenCode adapter installs and verifies the supervised agents and supervision skill

The OpenCode adapter SHALL provide agent definitions
`adapters/opencode/agents/opsx-supervisor.md`,
`opsx-acceptance-reviewer.md`, `opsx-fixer.md`, and `opsx-verifier.md`, each
carrying `model: "{env:OPSX_<ROLE>_MODEL}"` and
`variant: "{env:OPSX_<ROLE>_VARIANT}"` placeholders substituted at install
time in the same manner as the existing worker agents, and each carrying a
least-privilege `permission` block expressing that role's tool and subagent
allowlist. The adapter SHALL install the supervision skill alongside the
existing skills. The adapter installer's verification SHALL byte-compare
each installed supervised agent and the supervision skill against the
repository source and report any missing or differing file by name, in the
same manner as the existing plan-authoring reference verification.

#### Scenario: Install deploys the supervised agents with substitution

- **WHEN** the OpenCode adapter installer runs with the supervised roles
  resolved
- **THEN** the four agent definitions are installed with their
  `{env:...}` placeholders replaced by the resolved models and variants, and
  the supervision skill is installed alongside the existing skills

#### Scenario: Verification reports a stale or missing contract

- **WHEN** the installer verification runs and an installed supervised agent
  or the supervision skill is missing or differs from the repository source
- **THEN** verification reports the differing file by name rather than
  passing

#### Scenario: Unresolved supervised roles do not break installation

- **WHEN** the installer runs on a machine with no supervised roles
  configured
- **THEN** the existing agents, skills, and commands install exactly as
  before, and any supervised-agent placeholder substitution fails closed or
  is reported rather than corrupting the legacy agents

### Requirement: Supervised prompts run under their concrete role agents

For a registered supervised job executing under the OpenCode adapter, the
session bridge SHALL name the concrete agent for each supervised prompt:
the primary session runs under `opsx-supervisor`, and `acceptance_reviewer`,
`fixer`, and `verifier` prompts run under their respective agents, so the
role's permission contract applies to the session. Stage workers —
implement, review, archive, and create — SHALL continue to use the existing
direct-dispatch path with their existing agents. Non-supervised runs SHALL
behave exactly as before.

#### Scenario: The primary session runs under the supervisor agent

- **WHEN** the session bridge creates or prompts the primary session for a
  registered supervised job
- **THEN** the session is bound to the `opsx-supervisor` agent so its
  bounded permission contract applies

#### Scenario: An auxiliary role prompt runs under its own agent

- **WHEN** the bridge prompts for the `acceptance_reviewer`, `fixer`, or
  `verifier` role
- **THEN** the prompt carries that role's concrete agent, and the role's
  allowlist applies to the session

#### Scenario: Stage workers and legacy runs are unchanged

- **WHEN** a supervised job dispatches an implement, review, archive, or
  create stage worker, or any run executes without supervision
- **THEN** dispatch uses the existing direct-dispatch path and existing
  agents with no behavioral change

### Requirement: Warm fix rounds reuse the implement worker's OpenCode session

When `reuse_fix_sessions` is enabled for an OpenCode-backed plan, the orchestrator SHALL capture the OpenCode session id created by a successful implement dispatch into the change's state at `worker_sessions.implement`, and SHALL dispatch a later implement round that carries a corrective handoff (`latest_fix_prompt` set) with `--session <id>`, so the fix round continues the prior session instead of starting cold.

Capture SHALL be best-effort and SHALL NOT fail a stage when the session registry cannot be read. When a reused session no longer exists, the orchestrator SHALL clear the stored id and redispatch that round once without `--session` rather than failing the stage.

When `reuse_fix_sessions` is absent or false, or the plan's adapter is not `opencode`, dispatch SHALL be byte-identical to the behavior before this key existed.

#### Scenario: Fix round resumes the prior implement session

- **GIVEN** an OpenCode plan enables `reuse_fix_sessions` and a successful implement dispatch recorded `worker_sessions.implement`
- **WHEN** the change is dispatched again as an implement fix round with `latest_fix_prompt` set
- **THEN** the dispatched command includes `--session` with the recorded id

#### Scenario: Session capture failure does not fail the stage

- **WHEN** the OpenCode session registry cannot be read after a successful implement dispatch
- **THEN** no session id is recorded, the stage remains successful, and the next dispatch runs without `--session`

#### Scenario: Stale session fails open to one cold redispatch

- **WHEN** a fix round dispatched with `--session` logs `Session not found`
- **THEN** the orchestrator clears the stored session id and redispatches that round once without `--session`

#### Scenario: Default-off dispatch is unchanged

- **WHEN** `reuse_fix_sessions` is false or absent, or the plan uses a non-OpenCode adapter
- **THEN** implement dispatch adds no `--session` argument and behaves exactly as before the key existed
