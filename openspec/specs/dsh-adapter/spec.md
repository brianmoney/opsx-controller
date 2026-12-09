# dsh-adapter Specification

## Purpose

Define the DeepSeek Harness (`dsh`) adapter that packages the OpenSpec
controller workflow for dsh, providing the worker shim, role instruction
files, plan-manifest defaults, and installer that drive a single change
through the implement, review, and archive loop.

## Requirements

### Requirement: Worker shim

The adapter SHALL provide an executable shim at `bin/opsx-dsh-worker` that
accepts `--role implementer`, `--role reviewer`, or `--role archiver` followed
by the controller's worker input block as the final positional argument.

The shim SHALL compose the role's instruction file with the worker input block
into a single prompt and SHALL invoke dsh as
`dsh --profile headless [--patch <model-patch>] <prompt>` with the prompt as
one positional argument. The shim SHALL replace its own process image with dsh
(exec semantics) so that the controller's timeout and process-group signal
handling apply directly to the dsh process, and SHALL NOT write its own
content to stdout after composition.

The shim SHALL locate the role instruction file in the project controller
support directory first and the global controller support directory second,
and SHALL fail closed with a diagnostic naming the missing role file when
neither exists.

#### Scenario: Implementer dispatch through the shim

- **WHEN** a plan's `implement_invoke` is `opsx-dsh-worker --role implementer` and the controller appends the worker input block
- **THEN** the running process is dsh with the `headless` profile and a single positional prompt containing both the implementer instructions and the worker input block

#### Scenario: Shim exec preserves controller timeout handling

- **WHEN** the controller terminates the shim's process group on timeout
- **THEN** the dsh process itself receives the signal because the shim exec'd rather than forked

#### Scenario: Missing role file fails closed

- **WHEN** the shim is invoked with `--role reviewer` and no reviewer instruction file exists in either support directory
- **THEN** the shim exits non-zero with a diagnostic naming the missing file and does not launch dsh

### Requirement: Binary resolution

The shim SHALL resolve the dsh command in this order: the `DSH_BINARY`
environment variable (an executable path or a name looked up on `PATH`), then
`dsh` on `PATH`, then a pinned npx fallback
`npx --yes @deepseek-ai/dsh@0.1.0-rc.7`. When none is resolvable the shim
SHALL exit non-zero with a diagnostic naming the attempted sources.

The pinned fallback version SHALL be declared as a single constant in the shim
with a note that the CLI, profile, and patch contracts must be re-validated
before the pin is moved.

#### Scenario: Explicit binary wins

- **WHEN** `DSH_BINARY` names an executable and `dsh` also exists on `PATH`
- **THEN** the shim launches the `DSH_BINARY` executable

#### Scenario: Pinned npx fallback

- **WHEN** neither `DSH_BINARY` nor a `dsh` on `PATH` is available and `npx` is present
- **THEN** the shim launches dsh via `npx --yes @deepseek-ai/dsh@0.1.0-rc.7`

#### Scenario: No resolvable binary

- **WHEN** no resolution source yields an executable
- **THEN** the shim exits non-zero and the diagnostic names `DSH_BINARY`, `PATH`, and the pinned npx package

### Requirement: Model override via generated patch

When `OPSX_<ROLE>_MODEL` is set for the dispatched role, the shim SHALL split
the value into provider and model, map the provider through the built-in
mapping (`deepseek` → `deepseek-official`) overlaid by the
`OPSX_DSH_PROVIDER_MAP` JSON environment variable when set, and write a
top-level-array loader patch under `$DSH_HOME/patches/` that overrides the
`agent-default-model` plugin with a `config` map carrying the mapped provider
and model. The shim SHALL pass that file via `--patch`. The patch shape SHALL
be validated against the pinned dsh release; a provider-less
`OPSX_<ROLE>_MODEL` SHALL fail closed with a diagnostic because the validated
release requires a provider in the plugin config.

When `OPSX_<ROLE>_MODEL` is unset the shim SHALL pass no `--patch` and dsh's
shipped default model applies. The shim SHALL NOT write API keys, tokens, or
other secret values into patch files or prompts.

#### Scenario: Configured model produces a patch

- **WHEN** the reviewer role dispatches with `OPSX_REVIEWER_MODEL=deepseek/deepseek-chat`
- **THEN** dsh is launched with `--patch` pointing at a top-level-array YAML file whose `agent-default-model` entry carries `config` with the mapped provider and model

#### Scenario: Provider-less model fails closed

- **WHEN** a role dispatches with `OPSX_<ROLE>_MODEL` carrying no provider prefix
- **THEN** the shim exits non-zero with a diagnostic naming the role variable and the provider requirement, and does not launch dsh

#### Scenario: No configured model uses the dsh default

- **WHEN** the implementer role dispatches and `OPSX_IMPLEMENTER_MODEL` is unset
- **THEN** dsh is launched without `--patch`

#### Scenario: Provider overlay takes precedence

- **WHEN** `OPSX_DSH_PROVIDER_MAP` maps `deepseek` to a custom provider id and the model is `deepseek/deepseek-chat`
- **THEN** the generated patch names the custom provider id

### Requirement: Reasoning variants

When `OPSX_<ROLE>_VARIANT` is set for the dispatched role, the shim SHALL
resolve the canonical controller effort to a dsh reasoning effort: `low` maps
to `off`, `medium` maps to `low`, `high` maps to `high`, and `max` maps to
`max`. An unknown non-empty label SHALL print a role/value diagnostic and be
omitted so dsh's default effort applies. An empty or unset variant SHALL be
omitted.

Because the validated dsh release accepts the effort only through the
`agent-default-model` settings section of `$DSH_HOME/settings.yaml`, the shim
SHALL merge the resolved variant into exactly the `reasoningEffort` key of that
section, preserving every other key and section byte-for-byte, and SHALL
remove that key when the resolved variant is empty so a prior stage's effort
does not leak.

#### Scenario: Supported variant passes through

- **WHEN** the implementer role dispatches with `OPSX_IMPLEMENTER_VARIANT=high`
- **THEN** the shim sets `agent-default-model.reasoningEffort: high` in `$DSH_HOME/settings.yaml` and preserves unrelated settings

#### Scenario: Canonical medium maps to dsh low

- **WHEN** the reviewer role dispatches with `OPSX_REVIEWER_VARIANT=medium`
- **THEN** the shim sets `agent-default-model.reasoningEffort: low`

#### Scenario: Canonical low maps to dsh off

- **WHEN** the implementer role dispatches with `OPSX_IMPLEMENTER_VARIANT=low`
- **THEN** the shim sets `agent-default-model.reasoningEffort: off`

#### Scenario: Unknown variant is dropped

- **WHEN** a role dispatches with an unsupported `OPSX_<ROLE>_VARIANT` label
- **THEN** the shim prints a role/value diagnostic and leaves dsh's default effort in place

### Requirement: Generated patch accumulation is bounded

Before writing a new model patch the shim SHALL unlink shim-owned patch files
under `$DSH_HOME/patches/` matching its `opsx-*-model-*.yml` convention whose
modification time is older than one hour. The sweep SHALL be best effort: fresh
shim-owned files and operator-owned files remain intact, and individual
filesystem failures are ignored.

#### Scenario: Stale shim patch is reclaimed

- **WHEN** a shim-owned patch older than one hour exists and a new model patch is written
- **THEN** the stale file is removed and a fresh patch for the current role remains

#### Scenario: Fresh and foreign files are preserved

- **WHEN** the patches directory contains fresh shim-owned patches and unrelated operator files
- **THEN** only stale shim-owned patches are removed

### Requirement: Controlled dsh runtime environment

The shim SHALL establish `DSH_HOME` with the precedence: ambient `DSH_HOME`,
then `OPSX_DSH_HOME`, then a default under the user's state directory. The
shim SHALL set `DSH_PERMISSION_MODE=workspace-write`, `DSH_TOOLS_MODE=code`,
and `DSH_TELEMETRY_DISABLED=1` unless the operator has already set the
corresponding variable, and SHALL write a stable startup `AGENTS.md` into
`DSH_HOME` when one does not exist.

The shim SHALL NOT override operator-set dsh environment variables.

#### Scenario: Defaults applied on a clean environment

- **WHEN** the shim launches dsh with no dsh-related environment variables set
- **THEN** the dsh process runs with `DSH_PERMISSION_MODE=workspace-write`, `DSH_TOOLS_MODE=code`, `DSH_TELEMETRY_DISABLED=1`, and a `DSH_HOME` containing the startup `AGENTS.md`

#### Scenario: Operator overrides are respected

- **WHEN** the operator has set `DSH_PERMISSION_MODE` and `DSH_HOME` in the environment
- **THEN** the shim preserves both values and does not write the startup `AGENTS.md` over an existing file

### Requirement: Implementer role instructions

The adapter SHALL provide an implementer instruction file at
`agents/opsx-implementer.md` whose workflow directs the worker to:
- Parse the input block from the controller
- Read `AGENTS.md` if it exists
- Run live OpenSpec status and instructions
- Read the state file when it exists
- Trust cached context when `CONTEXT_CACHE_VALID=true`
- Always reread the tasks file for the active change
- Treat `LATEST_FIX_PROMPT` as highest-priority fix scope when non-empty
- Implement the next required work, keeping edits minimal and in scope
- Mark completed tasks in the change task file immediately
- Require appropriate implementation evidence before checking a task; trace the requirement, execution path, observation source, and applicable verification with claims limited to the exercised scope
- Assess unimplemented requirements by impact and disclose explicitly accepted deferrals with reason, impact, follow-up, and the accepting scope reference; reconcile accepted scope/specs/tasks without falsely checking work or misusing `(manual)`
- Reassess the root cause of a recurring critical before another correction
- Not commit, push, archive, rebase, or create branches
- Return exactly one JSON object in the success or blocked format as the final response

#### Scenario: Successful implementation with progress

- **WHEN** implementer receives valid input and tasks remain
- **THEN** implementer returns `{"status":"implemented","progress_made":true,...}` with `completed_tasks`, `files_touched`, `known_change_files`, and a `summary`

#### Scenario: Blocked implementation

- **WHEN** implementer encounters ambiguous or blocking conditions
- **THEN** implementer returns `{"status":"blocked","progress_made":false,...}` with a `reason` field

#### Scenario: Single JSON object output only

- **WHEN** implementer completes its work
- **THEN** the final response is exactly one JSON object with no markdown, headings, code fences, or commentary

### Requirement: Reviewer role instructions

The adapter SHALL provide a reviewer instruction file at
`agents/opsx-reviewer.md` whose workflow directs the worker to:
- Parse the input block
- Read repository guidance files
- Run live OpenSpec status, instructions, and `openspec validate <change> --strict`
- Trust cached context for stable background understanding when valid
- Reread verification-critical artifacts for the active round
- Independently trace accepted requirements to actual execution paths and evidence; a passing fixture or implementer claim SHALL NOT establish a broader proof scope
- Classify blocking omissions or materially incorrect accepted-scope behavior as `critical`, accepted-scope coverage/validation gaps as `warning`, and minor notes as `note`
- Cite the violated requirement and a concrete failing case for each blocking finding, and independently verify prior-critical closure with a stable locus for the same recurring defect
- Disclose accepted deferrals in the summary or existing artifact references without counting them as findings; essential accepted-scope behavior and required security/correctness guarantees remain blocking
- Return `verdict=pass` only when all three counts are zero
- Include a concise fix prompt when `verdict=fail`
- Return exactly one JSON object as the final response

#### Scenario: Clean review passes

- **WHEN** all implementation matches specs, tasks are complete, and validation passes
- **THEN** reviewer returns `{"status":"reviewed","verdict":"pass","finding_counts":{"critical":0,"warning":0,"note":0},"fix_prompt":"","next_phase":"archive"}`

#### Scenario: Review finds warnings

- **WHEN** implementation is correct but test coverage is incomplete (a warning)
- **THEN** reviewer returns `verdict=fail` with `warning > 0` and a fix prompt

#### Scenario: Review finds critical issues

- **WHEN** implementation is materially incorrect or missing required work
- **THEN** reviewer returns `verdict=fail` with `critical > 0` and a fix prompt

#### Scenario: Accepted deferral does not force another round

- **WHEN** a nonessential gap is explicitly accepted for deferral in the current scope/specs, its task is an identified plain follow-up, and all active automatable tasks and required guarantees are satisfied
- **THEN** the reviewer discloses the reason, impact, follow-up, and acceptance reference without adding that deferral to `finding_counts`, `findings`, or `fix_prompt`
- **AND** the missing deferred behavior alone does not prevent a passing review

#### Scenario: Synthetic evidence cannot prove a required live path

- **WHEN** an accepted requirement needs live execution but the implementation provides only scaffolding, caller assertions, or synthetic-only coverage
- **THEN** the reviewer records the unsupported accepted-scope behavior as a blocking finding rather than inferring live proof from green tests

### Requirement: Archiver role instructions

The adapter SHALL provide an archiver instruction file at
`agents/opsx-archiver.md` whose workflow directs the worker to:
- Parse the input block
- Read repository guidance and state file for `tracked_change_files`
- Validate archive readiness non-interactively
- Determine explicit archive commit scope before mutating files, including paths under `openspec/changes/<change>/` so the change-directory deletion is committable when tracked
- Fail closed if scope is ambiguous (return blocked JSON with triage)
- Sync delta specs from `openspec/changes/<change>/specs/` to `openspec/specs/` when unambiguous
- Move change to `openspec/changes/archive/YYYY-MM-DD-<change>`
- Check whether the change directory is tracked with `git ls-files -- openspec/changes/<change>`; when it is, stage the change-directory deletion together with the dated archive directory so the move is committed as one rename; when it is not, skip staging the deletion since there is none to stage
- Inspect staged files before committing — fail if any staged file falls outside the explicit archive set, and, when the change directory was tracked, fail if the deletions under `openspec/changes/<change>/` are not staged
- Create archive commit with exact message `archive(<change>): archive completed OpenSpec change`
- If move succeeds but commit fails, restore the change directory
- Never ask questions, never report success on failure
- Return exactly one JSON object as the final response

#### Scenario: Successful archive

- **WHEN** all checks pass and scope is clean
- **THEN** archiver returns `{"status":"archived","archive_path":"openspec/changes/archive/YYYY-MM-DD-<change>","spec_sync_status":"synced|no-delta","commit":"<sha>"}`

#### Scenario: Ambiguous archive scope

- **WHEN** the archiver cannot determine a narrow explicit staged set
- **THEN** archiver returns `{"status":"blocked","reason":"ambiguous archive commit scope","triage":{...}}` without mutating any files

#### Scenario: Commit failure with restore

- **WHEN** the move succeeds but `git commit` fails
- **THEN** archiver restores the change directory and returns a blocked result

### Requirement: Plan manifest adapter defaults

The orchestrator SHALL recognize `adapter = "dsh"` in a plan manifest and
resolve defaults of:
- `state_file`: `.opsx-controller/<change>.json`
- `implement_invoke`: `opsx-dsh-worker --role implementer`
- `review_invoke`: `opsx-dsh-worker --role reviewer`
- `archive_invoke`: `opsx-dsh-worker --role archiver`

Plan-provided `implement_invoke`, `review_invoke`, `archive_invoke`, and
`state_file` keys SHALL override these defaults. Models for dsh plans SHALL
resolve through the existing `[adapters.dsh]` configuration table and
`OPSX_*_MODEL` environment contract with no dsh-specific branching in the
resolver.

#### Scenario: dsh plan takes the direct path with no manual invokes

- **WHEN** a plan declares `adapter = "dsh"` and no invoke overrides
- **THEN** the implement, review, and archive stages dispatch through `opsx-dsh-worker` with the matching roles and the state file resolves to `.opsx-controller/<change>.json`

#### Scenario: Plan overrides win over defaults

- **WHEN** a plan declares `adapter = "dsh"` and an explicit `review_invoke`
- **THEN** the review stage uses the plan's command and the other stages use the dsh defaults

### Requirement: Durable state file

The adapter SHALL use the identical state schema v3 as defined in the core
contract, persisted to `.opsx-controller/<change-id>.json` at the project
root.

The state file SHALL contain all required fields: `version`, `change`,
`schema`, `status`, `phase`, `round`, `max_rounds`, `no_progress_streak`,
`latest_fix_prompt`, `last_result`, `task_counts`, `tracked_change_files`,
`context_cache`, `last_review`, `archive`, and `history`.

#### Scenario: State survives interrupted runs

- **WHEN** the controller writes state to `.opsx-controller/<change>.json` and the session is interrupted
- **THEN** the state file persists on disk with valid JSON and can be loaded on resume

#### Scenario: Malformed state file stops controller

- **WHEN** the state file exists but contains malformed JSON or is for a different change
- **THEN** the controller stops and reports that the operator must fix or remove the broken state file

### Requirement: Core contract preservation

The adapter SHALL preserve the full core contract without modification:
- Three-phase loop: implement → review → archive
- Strict review gate: any critical, warning, or note finding is blocking
- Bounded rounds: max 5 failed review rounds
- No-progress streak: stop after 2 consecutive no-progress implementations
- Single JSON object output from all phase workers
- Fail-closed on ambiguous conditions
- Archive only after fresh clean review

#### Scenario: Workflow matches other adapters

- **WHEN** the dsh adapter drives a change through the full loop
- **THEN** the sequence of phase transitions, state updates, and stop conditions is identical to the OpenCode, Claude Code, and Codex CLI adapters

#### Scenario: Review gate treats all finding types as blocking

- **WHEN** reviewer returns `finding_counts: {critical:0, warning:0, note:1}`
- **THEN** the controller treats this as a review failure and loops back to implement

### Requirement: The dsh installer deploys authoring guidance only

The adapter SHALL provide an install script at `install.sh` supporting:
- `--global`: installs the authoring support README and the `plan-authoring.md`
  reference to the global dsh controller support directory, and nothing else.
- `--project <path>`: installs the authoring support README and the
  `plan-authoring.md` reference to the project controller support directory, and
  nothing else.
- `--verify` and `--dry-run` modifiers, which apply to the selected mode: the
  first asserts the retained dsh inventory is present and the retired inventory
  absent and writes nothing, the second reports what would be installed and
  removed and writes nothing.

The dsh adapter is authoring-only. Its install SHALL NOT deploy the
`opsx-dsh-worker` worker shim, any `opsx-implementer`, `opsx-reviewer`, or
`opsx-archiver` role instruction file, or any other executable artifact —
including the `plan_validator.py` module and the `opsx-validate` entry point that
`shared-orchestrator-installation` places for the adapters that install the shared
payload — because DSH execution is unsupported and plan- and change-level
execution belongs to the OpenCode `opsx-orchestrator`. The install SHALL remove a
previously deployed shim or role file when it is attributable to OPSX, and SHALL
report and leave in place one that is not.

The install script SHALL fail with a usage message when no valid mode is
provided.

#### Scenario: Global install deploys authoring guidance only

- **WHEN** an operator runs `bash adapters/dsh/install.sh --global`
- **THEN** the dsh support directory contains exactly the support README and the
  `plan-authoring.md` reference, and no `agents` role files, worker shim,
  `plan_validator.py` module, or `opsx-validate` entry point are installed
  anywhere

#### Scenario: Project install deploys authoring guidance only

- **WHEN** an operator runs `bash adapters/dsh/install.sh --project /path/to/project`
- **THEN** `<path>/.opsx-controller/dsh` contains the support README and the
  `plan-authoring.md` reference and nothing executable, and
  `<path>/.opsx-controller/lib/plan_validator.py` and
  `<path>/.opsx-controller/bin/opsx-validate` are absent

#### Scenario: A legacy shim or role file is removed or reported

- **WHEN** `~/.local/bin/opsx-dsh-worker` or a previously deployed `agents/`
  role instruction file exists from a previous install
- **THEN** the installer removes it when it is attributable — a byte-identical
  re-render of the adapter source, or the phase-agent generator's marker comment
  for a role file — and reports the path otherwise, leaving it on disk

#### Scenario: Verification reports the dsh inventory

- **WHEN** an operator runs `bash adapters/dsh/install.sh --global --verify`
- **THEN** it reports the two retained authoring files as present, the retired
  shim and role files as absent, and exits zero

#### Scenario: No mode specified

- **WHEN** an operator runs `bash adapters/dsh/install.sh` with no arguments
- **THEN** the script prints a usage message and exits with non-zero code
