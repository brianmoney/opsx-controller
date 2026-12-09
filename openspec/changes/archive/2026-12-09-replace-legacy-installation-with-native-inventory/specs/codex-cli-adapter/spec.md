## REMOVED Requirements

### Requirement: Implementer phase agent

**Reason**: This requirement required an `agents/opsx-implementer.toml` whose
`model` was "substituted at install time with the `implementer` model resolved
for the `codex-cli` adapter", required that "the installed agent file SHALL
contain a concrete model identifier with no unsubstituted placeholder
remaining", and carried the scenario "Installed agent carries the resolved
model". This change stops installing any Codex `.toml` execution agent, so those
two install-time clauses and that scenario assert behaviour the Codex adapter no
longer has: after this change no installed `opsx-implementer.toml` exists for a
substituted model to appear in. Keeping them live would place a requirement that
a Codex install substitutes a model in the same file as the `Install script`
requirement that forbids installing the file at all. The source-file shape and
the agent's workflow bullets are still true and are restated, with the
install-time claims dropped, in the added requirement below.

**Migration**: No operator action. `adapters/codex-cli/agents/opsx-implementer.toml`
stays in the tree as an uninstalled generated source; a previously installed
`~/.codex/agents/opsx-implementer.toml` is removed by the installer's
attribution-gated cleanup when it is attributable to OPSX and reported by path
when it is not. The source file itself is deleted by
`retire-legacy-execution-and-supervision-runtime`.

### Requirement: Reviewer phase agent

**Reason**: This requirement required an `agents/opsx-reviewer.toml` whose
`model` was "substituted at install time with the `reviewer` model resolved for
the `codex-cli` adapter", required that "the installed agent file SHALL contain a
concrete model identifier with no unsubstituted placeholder remaining", and
carried the scenario "Installed agent carries the resolved model". This change
stops installing any Codex `.toml` execution agent, so no installed
`opsx-reviewer.toml` exists for those clauses or that scenario to describe, and
they contradict the `Install script` requirement in this same file. The
source-file shape, the strict classification rules, and the workflow bullets are
still true and are restated, with the install-time claims dropped, in the added
requirement below.

**Migration**: No operator action. `adapters/codex-cli/agents/opsx-reviewer.toml`
stays in the tree as an uninstalled generated source; a previously installed
`~/.codex/agents/opsx-reviewer.toml` is removed by the installer's
attribution-gated cleanup when it is attributable to OPSX and reported by path
when it is not. The source file itself is deleted by
`retire-legacy-execution-and-supervision-runtime`.

### Requirement: Archiver phase agent

**Reason**: This requirement required an `agents/opsx-archiver.toml` whose
`model` was "substituted at install time with the `archiver` model resolved for
the `codex-cli` adapter", required that "the installed agent file SHALL contain a
concrete model identifier with no unsubstituted placeholder remaining", and
carried the scenario "Installed agent carries the resolved model". This change
stops installing any Codex `.toml` execution agent, so no installed
`opsx-archiver.toml` exists for those clauses or that scenario to describe, and
they contradict the `Install script` requirement in this same file. The
source-file shape and the archive workflow bullets are still true and are
restated, with the install-time claims dropped, in the added requirement below.

**Migration**: No operator action. `adapters/codex-cli/agents/opsx-archiver.toml`
stays in the tree as an uninstalled generated source; a previously installed
`~/.codex/agents/opsx-archiver.toml` is removed by the installer's
attribution-gated cleanup when it is attributable to OPSX and reported by path
when it is not. The source file itself is deleted by
`retire-legacy-execution-and-supervision-runtime`.

## MODIFIED Requirements

### Requirement: Install script

The adapter SHALL provide an install script at `install.sh` supporting four
modes:
- `--global`: removes any previously deployed `opsx-drive` skill directory,
  then copies the retained Codex artifacts to the global Codex locations.
- `--project <path>`: removes any previously deployed `opsx-drive` skill
  directory, then copies the retained Codex artifacts to the project Codex
  locations and creates or updates `.codex/.gitignore` to ignore
  `opsx-controller/*.json`.
- `--plugin`: removes any stale `opsx-drive` skill from a regenerated plugin
  bundle, then creates a plugin bundle directory structure with
  `.codex-plugin/plugin.json` and the two retained authoring skills without an
  `opsx-drive` path.
- `--verify` and `--dry-run` modifiers, which apply to the selected mode: the
  first asserts the retained Codex inventory is present and the retired inventory
  absent and writes nothing, the second reports what would be installed and
  removed and writes nothing.

The retained Codex installed inventory SHALL be exactly: the authoring `opsx-plan`
skill, the `opsx-controller` skill, the state support README, the
`plan-authoring.md` reference, and the shared validator pair. The installer SHALL
NOT install a Codex execution agent, a controller-round implementer, reviewer, or
archiver `.toml` agent, a plugin execution agent copy, or the
`opsx-plan-manifest`, `opsx-plan-ops`, or `opsx-supervision` skill.

A retired Codex artifact that a previous install deployed SHALL be removed when
it is attributable to OPSX, and reported and left in place when it is not.

The installed Codex plan-authoring skill SHALL read
`plan-authoring.md` from the project controller support directory first and
the global controller support directory second. It SHALL state that Codex
plan-run is unsupported, direct per-change propose, apply, archive, and verify
work to upstream OpenSpec, and direct its structural self-check at the read-only
validator — `opsx-validate <doc>` when the entry point resolves on `PATH`,
otherwise `scripts/opsx-validate <doc>` from a repository checkout — rather than
at a compile adapter.

The install script SHALL fail with a usage message when no valid mode is
provided.

#### Scenario: Global install includes plan authoring

- **WHEN** a user runs `bash install.sh --global` from the adapter directory
- **THEN** any previously deployed `$HOME/.agents/skills/opsx-drive/`
  directory is removed, the installed Codex support files include the
  `opsx-plan` and `opsx-controller` skills, and the shared plan-authoring
  reference path is discoverable

#### Scenario: Global install installs no execution agent

- **WHEN** a user runs `bash install.sh --global` from the adapter directory
- **THEN** no `opsx-implementer`, `opsx-reviewer`, or `opsx-archiver` agent file
  is written to `~/.codex/agents`, and the installed skill set is exactly
  `opsx-plan` and `opsx-controller`

#### Scenario: Project install includes plan authoring

- **WHEN** a user runs `bash install.sh --project /path/to/project`
- **THEN** any previously deployed
  `/path/to/project/.agents/skills/opsx-drive/` directory is removed, and the
  project receives the retained skills and support files that make the
  project-level reference the first lookup location

#### Scenario: Plugin install packages plan authoring

- **WHEN** a user runs `bash install.sh --plugin`
- **THEN** the self-contained plugin includes the `opsx-plan` and
  `opsx-controller` skills, contains no `opsx-drive` path, and no plan-run
  entrypoint is advertised for Codex

#### Scenario: Plugin regeneration removes a retired skill copy

- **WHEN** a user runs `bash install.sh --plugin` on a bundle that still carries
  an `opsx-plan-manifest`, `opsx-plan-ops`, or `opsx-supervision` skill copy
- **THEN** the regenerated bundle contains those skills no more and still
  contains the two retained authoring skills

#### Scenario: A retired execution agent is reported and kept when it is not attributable

- **WHEN** a `~/.codex/agents` agent file differs from the adapter source and
  carries no generated marker
- **THEN** the installer reports that path as unattributed and leaves it on disk

#### Scenario: No validator entry point is resolvable

- **WHEN** the Codex plan-authoring skill can resolve neither `opsx-validate`
  nor `scripts/opsx-validate`
- **THEN** it reports that the Markdown plan was authored but not validated and
  names the missing entry point

#### Scenario: No compile adapter is configured

- **WHEN** the Codex plan-authoring skill authors and self-checks a document with
  no compile adapter and no controller model configured
- **THEN** it runs the read-only validator, reports no missing compile
  prerequisite, and directs plan execution and change work to the surfaces named
  above

#### Scenario: No mode specified

- **WHEN** a user runs `bash install.sh` with no arguments
- **THEN** the script prints a usage message and exits with non-zero code

### Requirement: Plugin manifest for marketplace distribution

The adapter SHALL provide a plugin manifest at `plugin/.codex-plugin/plugin.json`
conforming to the Codex plugin specification with:
- `name`, `version`, `description`, `author`
- `skills` pointing to `./skills/`
- `interface` with `displayName`, `shortDescription`, `category`, and
  `capabilities`

The manifest SHALL NOT register or describe `opsx-drive`.

The declared bundle surface SHALL be authoring-only: the `./skills/` directory a
regenerated bundle ships SHALL contain the `opsx-plan` and `opsx-controller`
skills and no retired or execution surface, and regenerating the bundle SHALL NOT
write a Codex execution agent into it.

#### Scenario: Plugin manifest is valid

- **WHEN** Codex loads the plugin manifest
- **THEN** no `opsx-drive` skill is registered or discoverable in the Codex
  plugin/skill browser

#### Scenario: The regenerated bundle declares authoring skills only

- **WHEN** `bash install.sh --plugin` regenerates the bundle and Codex reads the
  manifest's `./skills/` directory
- **THEN** the discoverable skills are `opsx-plan` and `opsx-controller` and no
  `opsx-plan-manifest`, `opsx-plan-ops`, `opsx-supervision`, or `opsx-ship` skill
  is discoverable

## ADDED Requirements

### Requirement: Implementer phase agent source

The adapter SHALL provide a Codex custom agent at `agents/opsx-implementer.toml` with:
- `name = "opsx-implementer"`
- `sandbox_mode = "workspace-write"`
- `model` declared in the source agent file as the `{env:OPSX_IMPLEMENTER_MODEL}` placeholder, which an install SHALL substitute only for a distribution that installs this file; the `codex-cli` adapter installs no Codex `.toml` execution agent, so its own install substitutes nothing here
- `model_reasoning_effort = "high"`
- `developer_instructions` containing the full implement phase workflow

The adapter SHALL leave this agent uninstalled. Because no Codex install deploys
it, the adapter SHALL NOT require an installed `opsx-implementer.toml`, a
concrete installed model identifier, or the absence of an unsubstituted
placeholder in an installed tree, and a distribution that does not install this
file SHALL NOT fail an install over its placeholder.

The implementer agent SHALL:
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
- Return exactly one line of JSON in the success or blocked format

#### Scenario: Successful implementation with progress

- **WHEN** implementer receives valid input and tasks remain
- **THEN** implementer returns `{"status":"implemented","progress_made":true,...}` with `completed_tasks`, `files_touched`, `known_change_files`, and a `summary`

#### Scenario: Blocked implementation

- **WHEN** implementer encounters ambiguous or blocking conditions
- **THEN** implementer returns `{"status":"blocked","progress_made":false,...}` with a `reason` field

#### Scenario: Single-line JSON output only

- **WHEN** implementer completes its work
- **THEN** the final response is exactly one line of JSON with no markdown, headings, code fences, or commentary

#### Scenario: Source agent declares the model placeholder

- **WHEN** an operator reads `adapters/codex-cli/agents/opsx-implementer.toml` in the repository
- **THEN** its `model` is the `{env:OPSX_IMPLEMENTER_MODEL}` placeholder, and the file declares no literal model identifier and no installed copy

### Requirement: Reviewer phase agent source

The adapter SHALL provide a Codex custom agent at `agents/opsx-reviewer.toml` with:
- `name = "opsx-reviewer"`
- `sandbox_mode = "read-only"`
- `model` declared in the source agent file as the `{env:OPSX_REVIEWER_MODEL}` placeholder, which an install SHALL substitute only for a distribution that installs this file; the `codex-cli` adapter installs no Codex `.toml` execution agent, so its own install substitutes nothing here
- `model_reasoning_effort = "high"`
- `developer_instructions` containing the full review phase workflow with strict classification rules

The adapter SHALL leave this agent uninstalled. Because no Codex install deploys
it, the adapter SHALL NOT require an installed `opsx-reviewer.toml`, a concrete
installed model identifier, or the absence of an unsubstituted placeholder in an
installed tree, and a distribution that does not install this file SHALL NOT fail
an install over its placeholder.

The reviewer agent SHALL:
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
- Return exactly one line of JSON

#### Scenario: Clean review passes

- **WHEN** all implementation matches specs, tasks are complete, and validation passes
- **THEN** reviewer returns `{"status":"reviewed","verdict":"pass","finding_counts":{"critical":0,"warning":0,"note":0},"fix_prompt":"","next_phase":"archive"}`

#### Scenario: Review finds warnings

- **WHEN** implementation is correct but test coverage is incomplete (a warning)
- **THEN** reviewer returns `{"status":"reviewed","verdict":"fail","finding_counts":{"critical":0,"warning":1,"note":0},"fix_prompt":"...","next_phase":"implement"}`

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

#### Scenario: Source agent declares the model placeholder

- **WHEN** an operator reads `adapters/codex-cli/agents/opsx-reviewer.toml` in the repository
- **THEN** its `model` is the `{env:OPSX_REVIEWER_MODEL}` placeholder, and the file declares no literal model identifier and no installed copy

### Requirement: Archiver phase agent source

The adapter SHALL provide a Codex custom agent at `agents/opsx-archiver.toml` with:
- `name = "opsx-archiver"`
- `sandbox_mode = "danger-full-access"`
- `model` declared in the source agent file as the `{env:OPSX_ARCHIVER_MODEL}` placeholder, which an install SHALL substitute only for a distribution that installs this file; the `codex-cli` adapter installs no Codex `.toml` execution agent, so its own install substitutes nothing here
- `model_reasoning_effort = "high"`
- `developer_instructions` containing the full archive phase workflow

The adapter SHALL leave this agent uninstalled. Because no Codex install deploys
it, the adapter SHALL NOT require an installed `opsx-archiver.toml`, a concrete
installed model identifier, or the absence of an unsubstituted placeholder in an
installed tree, and a distribution that does not install this file SHALL NOT fail
an install over its placeholder.

The archiver agent SHALL:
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
- Return exactly one line of JSON

#### Scenario: Successful archive

- **WHEN** all checks pass and scope is clean
- **THEN** archiver returns `{"status":"archived","archive_path":"openspec/changes/archive/YYYY-MM-DD-<change>","spec_sync_status":"synced|no-delta","commit":"<sha>"}` and the archive commit contains both the change-directory deletions and the dated archive directory

#### Scenario: Ambiguous archive scope

- **WHEN** the archiver cannot determine a narrow explicit staged set
- **THEN** archiver returns `{"status":"blocked","reason":"ambiguous archive commit scope","triage":{...}}` without mutating any files

#### Scenario: Unstaged change-directory deletion blocks the commit

- **WHEN** the change directory was tracked and the pre-commit staged-set inspection finds that the deletions under `openspec/changes/<change>/` are not staged
- **THEN** archiver returns a blocked result and does not create the archive commit

#### Scenario: Untracked change directory does not block the commit

- **WHEN** `git ls-files -- openspec/changes/<change>` lists no files before the move
- **THEN** the archiver skips staging a deletion, the pre-commit inspection does not require one, and the archiver can still reach `status=archived`

#### Scenario: Commit failure with restore

- **WHEN** the move succeeds but `git commit` fails
- **THEN** archiver restores the change directory and returns a blocked result

#### Scenario: Source agent declares the model placeholder

- **WHEN** an operator reads `adapters/codex-cli/agents/opsx-archiver.toml` in the repository
- **THEN** its `model` is the `{env:OPSX_ARCHIVER_MODEL}` placeholder, and the file declares no literal model identifier and no installed copy
