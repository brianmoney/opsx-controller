---
title: Agent-First Architecture Overhaul
doc_type: implementation-plan
status: completed
acceptance: phase
updated: 2026-12-11
human_gates:
  - retire-legacy-execution-and-supervision-runtime
---

> **COMPLETED — do not resume.** All eight changes were implemented and
> archived 2026-12-06 through 2026-12-10, and the `human_gates` stop was cleared
> by an explicit operator override (`HUMAN_GATES: none`) recorded in the run
> checkpoint. Acceptance is recorded in
> `openspec/changes/archive/2026-12-10-reconcile-agent-first-documentation-and-verify-execution/acceptance.md`;
> `openspec validate --all --strict` and the local install verify green.
> Open carry-forward: acceptance procedure P4 (split materialization with no
> deterministic tooling on `PATH`) was never executed — run and record its block
> when split materialization is next exercised, via `opsx-split-materializer`
> under the installed `opsx-validate`.

# Agent-First Architecture Overhaul

## Purpose

Consolidate OPSX on one execution authority — the OpenCode `opsx-orchestrator` —
and retire the parallel deterministic stack that competes with it: the
`opsx-plan` / `opsx-run` runtime and TOML compiler/manifests, the
autopilot/watcher, the supervised-service runtime (`lib/supervisor`, the
supervision modules, the service unit, and the four supervised agents), and the
separate `/opsx-ship` conductor.

The native model-level contract already works: Markdown plan authoring,
implement/review/archive rounds, acceptance tiers, human gates, the six-field run
ledger, the handoff record, optional authorized split replacement, and local-only
Git delivery. This plan protects that contract with regression coverage first,
then removes the compiler as an authoring dependency, moves model configuration
off the runner, and deletes the competing distribution surfaces before finally
retiring the runtime itself once nothing depends on it.

What the plan deliberately preserves: Markdown plan authoring, native
worker/review/gate/tier/handoff/split semantics, model configuration and its
precedence, local-only Git delivery, historical plans/archives/state, and
upstream OpenSpec. It does not redesign orchestration and adds no replacement
scheduler, ledger, telemetry layer, numeric review/dispatch cap, or
verification-only dispatch at `poc`/`phase`.

Sizing is an advisory observation, not a gate. The eight changes are cohesive
one-feature nodes at the boundaries where the repository is actually layered
(contract coverage, authoring dependency, model configuration, distribution
surfaces, installation inventory, runtime removal, documentation/acceptance).
No `split_authorizations` entry is declared: no node is two orthogonal
capabilities and none is declared as an independent deploy/rollback unit beyond
the phase order below.

Two constraints this plan must respect:

- **No compiled artifact is part of this plan.** It is consumed directly by the
  model-level `opsx-orchestrator`, and no TOML manifest is produced as part of
  this plan. The stop list is the `human_gates` field above, not a `pause_before`
  key.
- **A running agent does not see edited definitions.** Every change that edits
  agent bodies, commands, or installed assets takes effect only after a native
  reinstall/regeneration and a fresh session; the sequence section marks those
  boundaries explicitly.

## Capability Ownership

This plan proposes no new capability, so this section does not introduce a
capability directory. It uses the documented capability section to record
disposition ownership: every materially affected live capability has exactly one
owner for each retire or amend delta. The `Owner` column lists changes in
execution order where a capability is amended more than once; the sequencing
notes below state each successive delta and why the intermediate state is not
contradictory.

| Capability | Disposition | Owner | Delta |
|---|---|---|---|
| `adapter-aware-plan-compilation` | retire | change 2 | Remove the compile requirement from plan authoring and split verification; spec retired. |
| `adapter-model-configuration` | amend | changes 3, 7 | 3: required native roles; supervised/escalation/allowlist roles removed from supported install and validation. 7: remaining `opsx-plan models` CLI, allowlist, and supervised-role requirements removed. |
| `adaptive-plan-splitting` | amend | change 2 | Split authorization is verified by the read-only validator instead of the compiler; split authority and eligibility unchanged. |
| `archive-commit-hygiene` | amend | change 7 | Only clauses referencing deterministic delivery or run state, plus the adapter-consistency clause, which drops the retired Claude, Codex, and plugin archiver copies; native archive rules preserved. |
| `bounded-compile-prompt-context` | retire | change 2 | Compile-prompt bounding no longer has a subject. |
| `claude-code-plan-authoring` | amend | changes 2, 7 | 2: compile self-check replaced by the validator self-check, no compile claim. 7: the `opsx-run` single-change-loop clause and the shared `opsx-plan` / `opsx-run` install scenario retired, retaining adapter/plugin authoring packaging and upstream per-change routing. |
| `codex-cli-adapter` | amend | changes 2, 6, 7 | 2: compile/manifest requirements in the authoring surface. 6: installed skill and inventory surfaces. 7: `Implementer phase agent`, `Reviewer phase agent`, `Archiver phase agent`, `Durable state file`, `Core contract preservation`, and `Codex plans require the direct stage invokes` retired, preserving only the authoring install and plugin-manifest requirements. |
| `conductor-delegation-contract` | amend | changes 4, 5 | 4: `/opsx-ship` route retired. 5: canonical body source locations for the native roles. |
| `dsh-adapter` | amend | changes 6, 7 | 6: authoring-only installed artifacts. 7: `Worker shim`, `Binary resolution`, `Model override via generated patch`, `Reasoning variants`, `Generated patch accumulation is bounded`, `Controlled dsh runtime environment`, `Implementer role instructions`, `Reviewer role instructions`, `Archiver role instructions`, `Plan manifest adapter defaults`, `Durable state file`, and `Core contract preservation` retired; only authoring-only install and support requirements remain. |
| `durable-plan-supervision` | retire | change 7 | Supervision ledger, watchdog, recovery, budgets, and service requirements retired. |
| `finding-recurrence-detection` | retire | change 7 | Deterministic finding-recurrence detection retired with the controller. |
| `implementer-model-escalation` | retire | change 7 | Escalation roles and escalation path retired. |
| `orchestrator-module-layout` | retire | change 7 | Installed runtime module layout retired. |
| `per-change-conclusion-command` | retire | change 4 | `/opsx-ship` command contract retired. |
| `phase-agent-generation` | amend | changes 4, 5, 6, 7 | 4: ship command specs removed from generation. 5: native body inventory and canonical source locations. 6: installed generated artifacts. 7: controller-round reviewer body, its plugin copies and templates, and its generator entry removed. |
| `plan-authoring-guidance` | amend | changes 2, 7 | 2: compile self-check and manifest-skill pointer replaced by the validator self-check; Markdown semantics kept. 7: documentation no longer SHALL describe `opsx-plan` / `opsx-run`. |
| `plan-driven-claude-code-execution` | retire | change 7 | Claude Code plan-run via the deterministic controller retired. |
| `plan-driven-opencode-execution` | retire | change 7 | OpenCode plan-run via the deterministic controller retired. |
| `plan-git-delivery` | retire | change 7 | Deterministic delivery/commit mechanics retired; native local-only Git rules live in the handoff contract. |
| `plan-handoff-gate` | amend | change 7 | Only clauses referencing retired mechanics; the archiver clean-`HEAD` record and content proof are preserved. |
| `plan-manifest-lifecycle` | amend, then retire | changes 2, 7 | 2: live rules narrowed to references that do not require compilation. 7: the remaining manifest lifecycle retired with the compiler. |
| `plan-operator-cli` | retire | change 7 | `opsx-plan` subcommand surface retired. |
| `plan-run-observability` | amend | change 7 | Telemetry writing, the usage-emitter sidecar requirements, report, dashboard, live collection, and supervision-projection requirements retired; the offline pricing catalog and the offline read-only metrics aggregation are retained with no supervisor ledger query. |
| `plan-watch-handoff-visibility` | retire | change 7 | `opsx-watch-plan` handoff visibility retired. |
| `reviewer-corrective-handoff` | amend | changes 5, 7 | 5: source locations and body references for the native reviewer. 7: controller persistence of `last_review.fix_prompt` / `latest_fix_prompt` retired; native `fix_prompt` semantics preserved. |
| `shared-orchestrator-installation` | amend | changes 3, 6, 7 | 3: model resolution without `opsx-plan models`. 6: retained inventory including the validator. 7: autopilot unit and executable packaging removed. |
| `task-completeness-gates` | amend | change 7 | `Supervised repair verdicts never self-certify completion` and `Supervised completion reports pending manual tasks as an operator checklist` retired with their supervisor references; native manual-marker, advancement, reviewer, archiver, and implementer rules preserved. |
| `universal-installer` | amend | changes 6, 7 | 6: explicit retained inventory and removal-by-attribution, with the inherited exact-path legacy cleanup recorded as a content-blind exception carried forward. 7: `opsx-plan` / `opsx-run` / watcher and supervision packaging removed. |

Notes:

- Change 1 adds **no spec delta**: it pins existing native requirements in tests
  only. The four capabilities it names are owned for spec edits by change 2
  (`adaptive-plan-splitting`), changes 4 and 5
  (`conductor-delegation-contract`), change 7 (`plan-handoff-gate`), and changes
  5 and 7 (`reviewer-corrective-handoff`).
- Change 8 adds **no spec delta**. It reconciles documentation and proves the
  architecture; every requirement it checks was amended or retired by an earlier
  owner.
- No capability is retired twice and none is retired by a change that also
  depends on the retired behavior.

Sequencing notes for multi-owner capabilities:

- `adapter-model-configuration`: change 3 keeps `lib/models` and its precedence
  and only narrows the supported role set; the `opsx-plan models` CLI still
  exists and is simply no longer used by installers. Change 7 removes the CLI
  surface it no longer needs. Neither state contradicts the other because the
  requirement that changes in 3 is role support, not CLI availability.
- `dsh-adapter`: change 6 stops installing the worker shim and the
  controller-round role files, leaving authoring guidance. Change 7 retires the
  named execution requirements and deletes the shim, role, and template sources.
  DSH execution is unsupported after change 6 and impossible after change 7; no
  requirement asserts the opposite. `codex-cli-adapter`
  follows the same shape: change 2 removes the compile/manifest requirement from
  its authoring surface, change 6 stops installing the execution agent copies,
  and change 7 retires the execution requirements and deletes their sources,
  templates, and generator entries, leaving authoring only. No intermediate state
  contradicts another because the authoring install and plugin-manifest
  requirements survive every step.
- `phase-agent-generation`: change 4 removes ship entries from the command
  specifications, change 5 names the canonical body inventory, change 6 installs
  the generated artifacts, and change 7 removes the controller-round reviewer
  body together with its plugin copies, templates, and generator entry. Each
  delta covers a different requirement, and the generator contract (one canonical
  source, drift check) is unchanged throughout.
- `conductor-delegation-contract`: change 4 retires one route; change 5 moves
  where a body lives. Route availability and body location are independent
  requirements.
- `reviewer-corrective-handoff`: change 5 preserves the reviewer `fix_prompt`
  contract while relocating its source; change 7 retires only the controller's
  durable `last_review.fix_prompt` / `latest_fix_prompt` persistence, which no
  native requirement reads.
- `shared-orchestrator-installation`: change 3 removes the model-CLI dependency,
  change 6 rewrites what is installed, and change 7 removes the executable and
  autopilot packaging. Each later delta removes a surface the earlier one no
  longer requires.
- `universal-installer`, `plan-authoring-guidance`, and `plan-manifest-lifecycle`
  follow the same pattern: an earlier delta removes a dependency or adds the
  native description, and the later delta removes the now-unused surface. For
  `plan-manifest-lifecycle` specifically, change 2 narrows the live rules to
  references that do not require compilation, and change 7 retires the remainder
  with the compiler, so no intermediate state asserts a manifest requirement that
  authoring cannot satisfy.
- `claude-code-plan-authoring`: change 2 replaces the compile self-check with the
  validator self-check while the authoring packaging is untouched; change 7 then
  retires only the `opsx-run` loop clause and the shared `opsx-plan` / `opsx-run`
  install scenario. Authoring packaging and upstream routing survive both, so no
  intermediate state requires a retired executable.

## Phase 1: Preserve the Native Contract

### Change: `preserve-native-orchestrator-contracts`

**Purpose:** Pin the working native orchestrator's effective contracts in
regression coverage before any shared contract, agent body, or runtime is
touched.

**Depends on:** None.

**Capabilities:** `conductor-delegation-contract`, `plan-handoff-gate`,
`adaptive-plan-splitting`, `reviewer-corrective-handoff` — pinned by tests only;
this change carries no spec delta and its OpenSpec proposal declares
`skip_specs: true` (no behavioral change to capture).

**Scope:** Tests and fixtures only, under `tests/adapters/`, extending the
existing `convergence_fixture.py`, `handoff_fixture.py`, and `split_fixture.py`
patterns and the existing `test_plan_orchestrator_contract.py`,
`test_plan_handoff_gate.py`, `test_adaptive_plan_splitting.py`, and
`test_plan_convergence_controls.py` coverage. Do not add live-dispatch harnesses
and do not edit any file under `openspec/specs/`. Pin the following behaviours:

- standalone mode (`START_CHANGE: <slug>`, or `CHANGE` with no `PLAN`) versus
  named-plan mode, including that standalone consumes an already-authored change
  and never authors one;
- the `poc`/`phase` stage set (resolve, author on named plans only, validate,
  implement, review, fix while narrowing, archive, handoff record, record) and
  the release-only addition of a fresh `opsx-integration-auditor`;
- tier resolution precedence: node `**Acceptance:**` override, then invocation
  value, then plan frontmatter, then `poc`, with source recorded;
- plan-level `Acceptance:` overrides applying to one node only and never
  lowering a mandatory gate or human gate;
- human-gate resolution (explicit `HUMAN_GATES` replaces the frontmatter list,
  unknown slug fails closed) and the dependency-gated stop that refuses to start
  a later change whose dependency is gated;
- single-writer discipline and fresh independent review, including that a
  reviewer is never the writer or a session the writer spawned and that a moving
  tree fails the review;
- stable `blocker_id` identity, proper-subset closure with named closure
  evidence, and stop on no shrink, a new, renamed, split, or downgraded blocker;
- optional split authority exactness (parent, exact children, remapped
  dependencies, every parent obligation mapped exactly once, non-empty aggregate
  exit), freeze-before-rehome, and no child dispatch before a clean committed
  bound revision whose graph is verified;
- archiver explicit `IMPLEMENTATION_PATHS` and per-path content proof, the plan
  proof at `HEAD` when a plan is named, and the archive-only stop;
- local-only delivery: no push, remote branch, pull request, or merge;
- bounded six-field ledger bookkeeping (`change`, `stage`, `dispatch`,
  `gate result`, `evidence path`, `next action`) with no record-only writer
  dispatch;
- no numeric review or dispatch cap, with wall-clock `BUDGET` as the only
  runaway guard;
- the permission-denial rule: one reformulation attempt, then the stage is
  reported unqualified rather than retried indefinitely.

Add static checks over installed/generated artifacts where they are cheap and
deterministic (frontmatter permissions, tool lists, presence of the eight native
roles), but do not assert live model behaviour.

Sizing observation (advisory): one test surface, no pages or endpoints, about
twenty acceptance scenarios, roughly twelve tasks, and no expected production
diff outside `tests/`.

**Out of scope:** Changing any agent instruction, runtime, installer, or live
spec requirement; authoring a capability spec delta; adding a new ledger,
harness, scheduler, or dispatch simulator; asserting model output quality.

**Success parameters:** Each pinned contract has at least one test that fails
when it is altered; the covered failure classes are mode selection, tier
precedence, node override scope, human-gate replacement and unknown-slug
rejection, dependency-gated stop, reviewer independence, blocker-identity
closure and stop conditions, split exactness and freeze ordering, archiver
implementation-path and plan-at-`HEAD` proof, local-only delivery, ledger field
set, and the absence of a numeric cap. No non-test source file changes and no
file under `openspec/specs/` changes. `python3 -m unittest discover -t . -s tests`
and `node tests/opencode/test-opsx-usage-emitter.js` pass, and
`openspec validate --all --strict` passes.

### Change: `replace-plan-compile-dependency-with-readonly-validation`

**Purpose:** Remove the deterministic compiler as a requirement for Markdown plan
authoring and authorized split verification by adding a read-only structural
validator.

**Depends on:** `preserve-native-orchestrator-contracts`.

**Capabilities:** Retire `adapter-aware-plan-compilation` and
`bounded-compile-prompt-context`. Amend `plan-authoring-guidance`,
`adaptive-plan-splitting`, `plan-manifest-lifecycle`,
`claude-code-plan-authoring`, and `codex-cli-adapter` for their compile and
manifest requirements only.

**Scope:** Add one stdlib, read-only validator source and its tests only — the
module `scripts/plan_validator.py` and the thin executable entry point
`scripts/opsx-validate`. Installing them is the inventory change's job; this
change creates and tests the source and points instructions at it. The name
deliberately does not reuse `opsx-plan`, the entry point never imports the
deterministic runtime, and it is stdlib-only and self-contained so the inventory
change can install it as data. It validates exact and unique change slugs,
dependency existence and acyclicity, phase membership, `human_gates` slugs
resolving to `### Change:` headings, `acceptance` and node `**Acceptance:**`
values, split-authorization exactness (parent, exact children, remapped
dependencies, every mapped parent obligation resolved to exactly one child and
traceable to the parent's own text, non-empty aggregate exit; completeness of the
obligation map is a review judgment, not a validator proof), duplicate or
malformed sections, and the documented section set —
`## Purpose`, `## Capability Ownership`, at least one phase with `### Change:`
blocks, `## Recommended Sequence`, `## Overall Completion Criteria`,
`## Explicit Non-Goals`, and `## Suggested Manual Gates` — treating
`## Capability Ownership` as the documented capability section and accepting an
optional disposition table in it. It prints a diagnostic list and exits non-zero
on failure; it writes no files, keeps no state, dispatches nothing, and never
materialises an authoritative copy of the plan.

Update the OpenCode authoring command (`adapters/opencode/commands/opsx-plan.md`)
so its self-check invokes the validator and never a `~/.local/bin/opsx-plan`
executable; until the inventory change installs the entry point, the command
resolves `scripts/opsx-validate` from the repository checkout, and afterwards it
uses `opsx-validate` on `PATH`. Update `core/plan-authoring.md`, the Claude
authoring skill (`adapters/claude-code/skills/opsx-plan/SKILL.md`) and its
command template, the Codex authoring surface, the `opsx-orchestrator` split
requirement (revalidate with the validator instead of `opsx-plan compile`), and
`opsx-split-materializer` verification — each only after the validator source and
its passing tests are in place earlier in the same round, so no agent instruction
points at a missing tool. Replace the compile
self-check in `core/plan-authoring.md` with the validator self-check, and record
there that `## Capability Ownership` is required in every implementation plan,
with the disposition table optional when no capability is proposed; the validator
accepts that shape.

Amend `plan-authoring-guidance`, `adaptive-plan-splitting`,
`plan-manifest-lifecycle`, `claude-code-plan-authoring`, and
`codex-cli-adapter` to keep every Markdown semantic that survives — phases,
exact slugs and dependencies, acceptance and per-node overrides, `human_gates`,
scope/out-of-scope, executable success parameters, authorized splits and
obligation maps, and completion criteria — and to retire their compile and
manifest requirements rather than restate them. Retire
`adapter-aware-plan-compilation` and `bounded-compile-prompt-context`. Add
validator tests covering one valid plan and rejection cases for a duplicate id, a
dependency cycle, an unknown dependency, an unknown human-gate slug, and a
malformed split authorization.

Sizing observation (advisory): one new CLI surface, no pages or endpoints, about
six acceptance scenarios, roughly nine tasks, and roughly 450 expected production
changed lines.

**Out of scope:** Deleting the compiler, manifests, or any runtime module (that is
the gated retirement change); changing split authority or eligibility semantics;
introducing a secondary plan representation, cache, or execution state; retaining
any fallback compile requirement for authoring or split verification.

**Success parameters:** With `opsx-plan` absent from `PATH`, the authoring
self-check and authorized split verification both complete using
`scripts/opsx-validate` from the repository checkout; a valid plan exits zero,
and each malformed case above exits non-zero with a diagnostic naming the
offending slug, edge, gate, section, or split field; running the validator twice
leaves the worktree unchanged and starts no process. The validator is stdlib-only
and installable as data, but this change does not install it and no parameter
here requires installed execution; the inventory change proves installation and
out-of-checkout execution. No plan-authoring guidance, OpenCode plan command,
Claude or Codex authoring surface, split-verification instruction, or amended spec
owned by this change still requires compilation or a manifest for authoring or
split proof — the global no-live-spec claim belongs to the retirement change. The
delta specs for `adapter-aware-plan-compilation`,
`bounded-compile-prompt-context`, `plan-authoring-guidance`,
`adaptive-plan-splitting`, `plan-manifest-lifecycle`,
`claude-code-plan-authoring`, and `codex-cli-adapter` validate under
`openspec validate --all --strict`; both test suites pass.

### Change: `extract-runtime-independent-model-configuration`

**Purpose:** Resolve and install supported model/variant configuration without
the deterministic runner.

**Depends on:** `preserve-native-orchestrator-contracts`.

**Capabilities:** `adapter-model-configuration`,
`shared-orchestrator-installation`.

**Scope:** Keep `lib/models` as the configuration source and keep its existing
precedence exactly: repository-local `[adapters.<adapter>]`, then user-global
`[adapters.<adapter>]`, then repository-local `[defaults]`, then user-global
`[defaults]`, then the ambient environment (`OPSX_<ROLE>_MODEL` and
`OPSX_<ROLE>_VARIANT`). Add a small non-runner resolver/validation entry point
that installers call instead of `opsx-plan models`. The resolver validates the
required native roles (`controller`, `implementer`, `reviewer`, `archiver`) and
their effective variants. When no configuration file exists, it seeds one
containing only those four base roles, using the ambient `OPSX_*_MODEL` and
`OPSX_*_VARIANT` values; it does not ship or invent a built-in model table.
First-run installation therefore succeeds only when the environment supplies all
four required roles, and fails closed with an actionable message naming the
missing `OPSX_<ROLE>_MODEL` values when neither a file nor the environment
provides them. When a configuration exists but is incomplete, it fails closed
before any install writes and returns an actionable response naming the role and
the file that must define it. It never rewrites an existing configuration file.
Remove escalation, supervised, and allowlist roles from supported install and
validation while leaving unknown keys unread rather than rejected. Validate
OpenCode model identifiers and variants, document the Claude and Codex forms, and
preserve effective model/variant selection for every installed agent. Clean
`models.example.toml` to the four supported roles and remove its escalation,
supervised, and allowlist examples.

Amend `adapter-model-configuration` (required native roles; supervised,
escalation, and allowlist roles out of supported install and validation) and
`shared-orchestrator-installation` (model setup without `opsx-plan models`).

Tests: a fresh first run with no configuration file and a complete environment
seeds the four roles and resolves; a fresh first run with no file and no
environment fails closed with an actionable message; an existing four-base-role
configuration resolves unchanged; an existing configuration missing a required
role fails closed and is left byte-identical; a base-role change flows through to
the rendered agent model/variant.

Sizing observation (advisory): one model-resolution surface, no pages or
endpoints, about four acceptance scenarios, roughly six tasks, and roughly 250
expected production changed lines.

**Out of scope:** Changing precedence or deleting `lib/models`; rewriting a user
model file; moving configuration into client global files; deleting the supervised
runtime or its roles (that is the gated retirement change).

**Success parameters:** Fresh global and project installs resolve models with no
`opsx-plan` executable on `PATH`. With no configuration file and all four
`OPSX_*_MODEL` values present, the first run seeds a file containing exactly the
four base roles and completes; with neither a file nor those values it aborts
with a non-zero exit and a message naming the missing roles. An existing
configuration missing a required role aborts the install with a non-zero exit and
a message naming the role, and the file's bytes are unchanged. The inspected
existing four-base-role OpenCode configuration resolves to the same effective
roles, models, and variants as before; changing a base role changes the rendered
agent model/variant in the installed artifact; `models.example.toml` lists only
the four supported roles. The delta specs for `adapter-model-configuration` and
`shared-orchestrator-installation` validate under
`openspec validate --all --strict`; both test suites pass.

## Phase 2: Remove Competing Distribution Surfaces

### Change: `retire-opsx-ship-conductor`

**Purpose:** Remove the separate single-change conductor and retain one native
lifecycle.

**Depends on:** `preserve-native-orchestrator-contracts`.

**Capabilities:** Retire `per-change-conclusion-command`. Amend
`conductor-delegation-contract` and `phase-agent-generation` for their ship
surfaces.

**Scope:** Delete the canonical ship command (`per-change-conclusion-command`),
`core/commands/opsx-ship.md`, the OpenCode ship agent and command files, the
Claude and Codex ship skills (`adapters/*/skills/opsx-ship/`), the ship command
templates (`adapters/opencode/command-templates/opsx-ship.md.tmpl`,
`adapters/claude-code/command-templates/opsx-ship.md.tmpl`, and
`adapters/codex-cli/command-templates/opsx-ship.md.tmpl`), the plugin skill and
command-template copies (`plugins/opsx-controller/skills/opsx-ship/` and
`plugins/opsx-controller/command-templates/opsx-ship.md.tmpl`,
`adapters/codex-cli/plugin/skills/opsx-ship/`), and the ship generator command
specifications with their tests. Remove installed ship assets in every supported
installer.

Update the documents that route operators to it so they name only the two native
routes — a named Markdown plan and a standalone already-authored change:
`README.md`, `AGENTS.md`, the operator workflow and runbooks,
`adapters/opencode/agents/opsx-orchestrator.md` (its two `/opsx-ship` references),
`core/plan-authoring.md` (the legacy-conductor paragraph), and
`skills/opsx-controller/SKILL.md` (the interactive single-change paragraph).

Amend `conductor-delegation-contract` so the supported route set excludes the
ship conductor, and amend `phase-agent-generation` so the ship command
specifications are not part of the generated surface. Preserve the upstream
propose/apply/author path and native archival. Archived changes, completed plan
documents, and explicitly historical notes keep their existing wording.

Sizing observation (advisory): one entrypoint surface, no pages or endpoints,
about four acceptance scenarios, roughly seven tasks, and roughly 300 expected
production changed lines (mostly deletions).

**Out of scope:** Removing deterministic `opsx-run` (a separate gated change);
porting ship retry budgets, store routing, zero-finding review, or a mandatory
separate verification stage anywhere; adding a compatibility alias or deprecation
shim; editing archived records to remove historical mentions.

**Success parameters:** No supported entrypoint, installer inventory entry,
skill, command, generated surface, live operator instruction, or documentation
route owned by this change installs, invokes, or routes `/opsx-ship`; remaining
mentions are confined to archived changes, completed plan documents, and
explicitly historical notes. The generator `--check` passes against the reduced
output set and reports no missing ship artifact. The delta specs for
`per-change-conclusion-command`, `conductor-delegation-contract`, and
`phase-agent-generation` validate under `openspec validate --all --strict`; both
test suites pass.

### Change: `consolidate-native-agent-instruction-sources`

**Purpose:** Move retained native agent bodies into the existing canonical
client-neutral source and render supported distributions through the single
generator without changing effective instructions or permissions.

**Depends on:** `preserve-native-orchestrator-contracts`,
`replace-plan-compile-dependency-with-readonly-validation`,
`retire-opsx-ship-conductor`.

**Capabilities:** `phase-agent-generation`, `conductor-delegation-contract`,
`reviewer-corrective-handoff`.

**Scope:** Author canonical bodies for the six native roles that are still
hand-authored: `core/phase-agents/orchestrator.md`,
`core/phase-agents/change-writer.md`, `core/phase-agents/review.md`,
`core/phase-agents/integration-auditor.md`, `core/phase-agents/repo-hygiene.md`,
and `core/phase-agents/split-materializer.md`, alongside the existing
`core/phase-agents/implementer.md`, `core/phase-agents/reviewer.md`, and
`core/phase-agents/archiver.md`. `reviewer.md` is the controller-round reviewer
body (`opsx-reviewer`) and is distinct from the native reviewer body
`review.md`; it stays in place here and is deleted by the retirement change.
Keep thin per-client templates under `adapters/*/agent-templates/` for
frontmatter, permissions, tool identifiers, and client-specific lookup paths.
Extend `scripts/generate-phase-agents.py` rather than adding a second generator,
and extend `tests/adapters/test_generated_phase_agents.py` plus the parity tests.
Move OpenCode-specific lookup paths and tool IDs into adapter binding/guidance so
the canonical body stays client-neutral. Preserve exact native semantics: stage
set, tier resolution, human gates, read-only reviewer and auditor boundaries,
local-only delivery, and split authority. The Claude, Codex, and dsh
controller-round copies of implementer, reviewer, and archiver continue to
generate unchanged until the inventory change retires them; because OpenCode is
the sole execution authority, those copies are not migrated to native roles.

Amend `phase-agent-generation` (body inventory and canonical source locations),
`conductor-delegation-contract` (where the orchestrator body lives), and
`reviewer-corrective-handoff` (where the reviewer body lives) without changing
their native requirements.

Sizing observation (advisory): one generated-artifact surface, no pages or
endpoints, about five acceptance scenarios, roughly nine tasks, and roughly 500
expected production changed lines (mostly moves).

**Out of scope:** Porting orchestration to other clients; changing acceptance or
review policy, permissions, or tool grants; removing the controller-round
reviewer while the deterministic runtime still exists; a second generator or a
parallel template tree.

**Success parameters:** A shared policy edit requires exactly one canonical body
edit, with no per-client duplication; every supported generated artifact
regenerates byte-identically and `--check` fails on a hand edit; permission and
tool boundaries and effective stage semantics are unchanged, proved by the
baseline contract tests from the first change still passing unmodified; the
OpenCode generated artifacts parse and list the eight native roles
(`opsx-orchestrator`, `opsx-change-writer`, `opsx-review`,
`opsx-integration-auditor`, `opsx-repo-hygiene`, `opsx-split-materializer`,
`opsx-implementer`, `opsx-archiver`); dsh output is unchanged. The delta specs
for `phase-agent-generation`, `conductor-delegation-contract`, and
`reviewer-corrective-handoff` validate under `openspec validate --all --strict`;
both test suites pass.

### Change: `replace-legacy-installation-with-native-inventory`

**Purpose:** Install only supported OPSX artifacts from an explicit inventory and
remove obsolete OPSX-owned installed copies at global and project scope under
this change's two-tier attribution rule, with the inherited exact-path cleanup
lines recorded as an exception in Scope and Success parameters.

**Depends on:** `extract-runtime-independent-model-configuration`,
`retire-opsx-ship-conductor`, `consolidate-native-agent-instruction-sources`.

**Capabilities:** `shared-orchestrator-installation`, `universal-installer`,
`codex-cli-adapter`, `dsh-adapter`, `phase-agent-generation`.

**Scope:** Rewrite the root and adapter installers around one explicit retained
inventory, named in the installer code and asserted by `--verify`:

- **Agents (eight, OpenCode):** `opsx-orchestrator`, `opsx-change-writer`,
  `opsx-review`, `opsx-integration-auditor`, `opsx-repo-hygiene`,
  `opsx-split-materializer`, `opsx-implementer`, `opsx-archiver`. Because
  OpenCode is the sole execution authority, Claude and Codex install no execution
  agents: Claude keeps `opsx-plan-author`, and Codex keeps its authoring plugin
  surfaces only.
- **Skills:** the public `opsx-controller` skill (root `skills/opsx-controller/`,
  with its `references/`) and the authoring `opsx-plan` skill
  (`adapters/claude-code/skills/opsx-plan/`,
  `adapters/codex-cli/skills/opsx-plan/`). The Codex plugin keeps
  `opsx-controller` and `opsx-plan` and no others; the Claude plugin keeps its
  authoring `opsx-plan` skill and no ship skill.
- **Commands:** the OpenCode authoring command `/opsx-plan`, which invokes
  `opsx-validate` and never a `~/.local/bin/opsx-plan` executable. This is the
  only retained OPSX command; `/opsx-ship` and `/opsx-status` are not installed.
- **Validator:** the module `plan_validator.py` installed as
  `~/.local/lib/opsx-controller/plan_validator.py` (project
  `.opsx-controller/lib/plan_validator.py`) plus the entry point installed as
  `~/.local/bin/opsx-validate` (project `.opsx-controller/bin/opsx-validate`),
  with a presence, executable-bit, and out-of-checkout smoke check for both.
- **Model configuration:** the resolved `models.toml` handling from the model
  configuration change, with no `opsx-plan models` call.
- **Support documents:** the state README and the plan-authoring reference.

Do not install the deterministic runtime, its libraries or executables
(`opsx-plan`, `opsx-run`, `opsx-watch-plan`), the watcher, the
autopilot/supervisor units, `opsx-supervise`, `opsx-worker-exec`, the DSH worker
shim, the ship surface, the four supervised agents, the controller-round
`opsx-reviewer`, `opsx-status`, the `opsx-plan-manifest`, `opsx-plan-ops`, and
`opsx-supervision` skills, the Claude, Codex, and DSH controller-round
implementer/reviewer/archiver copies, the Claude and Codex plugin execution agent
copies, or the usage-emitter plugin.

Retire the `opsx-supervision` skill from the installed surface, from the
controller skill's documented surface list and `references/`, and from the
orchestrator agent's `skill` allow-list, which today grants exactly
`"opsx-supervision"`; after this change that allow-list names no retired skill,
and this change adds no new skill permission. Update installer verification
accordingly; the skill's source deletion belongs to the retirement change.
`opsx-status` wraps the retired status command: stop installing it here, and
record the retirement change as the owner that deletes its source.

Keep `adapters/dsh` as an authoring-only adapter: its installer deploys
`adapters/dsh/support/opsx-controller-state-README.md` as the installed support
README and `core/plan-authoring.md` as the installed `plan-authoring.md`
reference (global `~/.config/opsx-controller/dsh/plan-authoring.md`, project
`.opsx-controller/dsh/plan-authoring.md`), and nothing executable — no worker
shim, no role agent files. Amend `dsh-adapter` (authoring-only installed
artifacts), `shared-orchestrator-installation` and `universal-installer`
(explicit retained inventory and removal by attribution, with the inherited
exact-path legacy cleanup recorded as a content-blind exception carried
forward), `codex-cli-adapter` (installed skill set and authoring-only
surfaces), and `phase-agent-generation` (installed agent artifacts).

Because this change installs the entry point, it also repoints the
`opsx-orchestrator` split requirement and the `opsx-split-materializer`
verification instruction from `scripts/opsx-validate` to `opsx-validate` on
`PATH`, so authorized split revalidation works in an installed environment with
no source checkout. The repoint changes no requirement — `adaptive-plan-splitting`
already requires validator verification — only the resolved invocation moves to
`PATH`.

Retire the Claude, Codex, and plugin execution agent copies from the installed
surface: `adapters/claude-code/agents/{opsx-implementer,opsx-reviewer,opsx-archiver}.md`,
`adapters/codex-cli/agents/{opsx-implementer,opsx-reviewer,opsx-archiver}.toml`,
`adapters/codex-cli/plugin/agents/{opsx-implementer,opsx-reviewer,opsx-archiver}.toml`,
and `plugins/opsx-controller/agents/{opsx-implementer,opsx-reviewer,opsx-archiver}.md`.
Claude keeps `opsx-plan-author` and the Codex authoring plugin keeps its manifest
and authoring skills. Their source, template, and generator removal belongs to
the retirement change.

Stop installing the usage-emitter plugin (`adapters/opencode/plugins/opsx-usage-emitter.js`):
once telemetry writing retires there is no supported consumer, so it is removed
rather than retained as an inert no-op, and its source and node test are deleted
by the retirement change.

Add a preview mode and a verification mode that assert both presence of the
retained inventory and absence of the retired inventory at global and project
scope. Detect legacy copies by known path, content, and generated marker; report
ambiguous or locally modified copies instead of deleting them, and never delete a
file the installer cannot attribute to OPSX. That floor is this change's own rule
and governs the retired paths whose cleanup this change introduces. It does not
reach four inherited exact-path cleanup lines — the ship, `opsx-drive`,
superseded-command, and nested `opsx-controller.md` assets — which remain exactly
as `retire-opsx-ship-conductor` and `remove-legacy-command-surfaces` left them
and are not content-gated here: they delete at their exact paths without content
attribution, so a user file placed at one of those paths is deleted. That is a
pre-existing, content-blind, carried-forward risk that this change records rather
than repairs; closing it would require amending those archived changes' pinned
tests and is out of scope.

Update project snippets and state READMEs to describe the native state, and
preserve user files, upstream tooling, sessions, historical records, and non-OPSX
configuration outside the declared retired-path inventory — except at the
inherited exact paths named in the previous paragraph, where the archived cleanup
removes a colliding file without content attribution. Verify both a fresh install
and an upgrade from the current legacy installation.

Sizing observation (advisory): two surfaces (install inventory and verification),
no pages or endpoints, about seven acceptance scenarios, roughly eleven tasks,
and roughly 700 expected production changed lines.

**Out of scope:** Deleting runtime source (that is the gated retirement change);
deleting user configuration, history, plans, or telemetry; adding a new adapter;
going looking for or cleaning non-OPSX files or directories beyond the declared
retired-path inventory; the inherited exact paths recorded above are carried
forward rather than repaired, so a non-OPSX file colliding with one of them is
removed by the recorded exception instead of preserved.

**Success parameters:** Fresh and upgrade installs at both scopes contain
every artifact in the declared inventory — the eight native agents, the two
skills, the authoring command, the `plan_validator.py` module, the
`opsx-validate` entry point, model configuration, and the support documents —
and none of the retired artifacts listed above; `--verify` exits non-zero when
a retained artifact is missing or a retired artifact is present, and zero when
both hold; `plan_validator.py` is present at its installed module path and
`opsx-validate` is executable and runs a validation outside a repository
checkout; a locally-modified or foreign file at a retired path whose cleanup
this change introduces is reported and left on disk — the inherited exact-path
`rm -f` / `rm -rf` lines for the ship, `opsx-drive`, superseded-command, and
nested `opsx-controller` assets remain exactly as `retire-opsx-ship-conductor`
and `remove-legacy-command-surfaces` left them, are not content-gated here,
and are recorded as a pre-existing content-blind risk carried forward, so a
user file placed exactly at one of those paths is still deleted (see the
change's design and carry-forward note); reopening an archived change in order
to content-gate those lines is out of scope; the effective OpenCode
configuration exposes exactly the eight native agents, with no `opsx-status`,
ship, supervised, controller-round reviewer, or usage-emitter entry, and the
installed orchestrator's skill allow-list grants no retired skill; the Claude
and Codex installs contain no execution agent copy, and the dsh install
contains only the support README and the `plan-authoring.md` reference;
authorized split revalidation runs from the installed `opsx-validate` entry
point outside a repository checkout. The delta specs for
`shared-orchestrator-installation`, `universal-installer`,
`codex-cli-adapter`, `dsh-adapter`, and `phase-agent-generation` validate
under `openspec validate --all --strict`; both test suites pass.

## Phase 3: Retire the Legacy Runtime

### Change: `retire-legacy-execution-and-supervision-runtime`

**Purpose:** Remove the deterministic plan engine, TOML compiler/manifest
tooling, single-change runner, autopilot/watcher, supervised-service runtime,
remaining controller-round distribution, and DSH dispatch shim once the native
path is self-sufficient.

**Depends on:** `replace-plan-compile-dependency-with-readonly-validation`,
`replace-legacy-installation-with-native-inventory`.

**Capabilities:** Retire `durable-plan-supervision`, `orchestrator-module-layout`,
`plan-operator-cli`, `plan-watch-handoff-visibility`,
`implementer-model-escalation`, `finding-recurrence-detection`,
`plan-git-delivery`, `plan-driven-claude-code-execution`,
`plan-driven-opencode-execution`, and the remaining compile/manifest
requirements of `plan-manifest-lifecycle`. Amend `plan-run-observability`,
`phase-agent-generation`, `reviewer-corrective-handoff`,
`adapter-model-configuration`, `shared-orchestrator-installation`,
`universal-installer`, `plan-authoring-guidance`, `dsh-adapter`,
`codex-cli-adapter`, `claude-code-plan-authoring`,
`task-completeness-gates`, `archive-commit-hygiene`, and `plan-handoff-gate`.

**Acceptance:** phase.

**Scope:** Delete `orchestrator/opsx-plan.py` and the whole `lib/orchestrator`
package: `__init__.py`, `base.py`, `cmd_archive_plan.py`, `cmd_autopilot.py`,
`cmd_autopilot_install.py`, `cmd_doctor.py`, `cmd_gates.py`, `cmd_logs.py`,
`cmd_models.py`, `cmd_run_one.py`, `cmd_status.py`, `cmd_supervise.py`,
`cmd_use.py`, `compiler.py`, `cost.py`, `dashboard.py`, `delivery.py`,
`doctor.py`, `evidence_creep.py`, `groundtruth.py`, `journal_dispatch.py`,
`logs.py`, `planref.py`, `report.py`, `state.py`, `supervision.py`,
`supervision_service.py`, and `telemetry.py`. Delete `lib/supervisor` with its
service, shims, unit templates, model roles, agents, and documentation; the
controller-round branches, `core/phase-agents/reviewer.md`, the
`plugins/opsx-controller/agents/opsx-reviewer.md` and
`plugins/opsx-controller/agent-templates/opsx-reviewer.md.tmpl` copies, the
`opsx-reviewer` generator output specification, and every remaining
`opsx-reviewer` agent copy; the `scripts/install-orchestrator.sh`,
`scripts/opsx-watch-plan`, and autopilot installer entry points; the OpenCode
`opsx-supervise`, `opsx-worker-exec`, and `opsx-status` sources; the usage-emitter
plugin (`adapters/opencode/plugins/opsx-usage-emitter.js` and its
`package.json`) with `tests/opencode/test-opsx-usage-emitter.js`; the
`skills/opsx-plan-manifest`, `skills/opsx-plan-ops`, and `skills/opsx-supervision`
sources and the `adapters/codex-cli/plugin/skills/opsx-plan-manifest/`,
`adapters/codex-cli/plugin/skills/opsx-plan-ops/`, and
`adapters/codex-cli/plugin/skills/opsx-supervision/` copies; the four supervised OpenCode agents
(`adapters/opencode/agents/{opsx-supervisor,opsx-acceptance-reviewer,opsx-fixer,opsx-verifier}.md`)
and `systemd/opsx-supervise.service.in`; the supervision documentation
(`docs/opsx-supervision-runbook.md`, `docs/opsx-supervision-service.md`,
`core/plan-supervision.md`, `orchestrator/README.md`, and `orchestrator/samples/`);
the Claude, Codex, plugin, and DSH controller-round execution agent copies
with their agent templates and generator output specifications
(`adapters/claude-code/agents/{opsx-implementer,opsx-reviewer,opsx-archiver}.md`,
`adapters/codex-cli/agents/*.toml`, `adapters/codex-cli/plugin/agents/*.toml`,
`plugins/opsx-controller/agents/{opsx-implementer,opsx-archiver}.md`,
`plugins/opsx-controller/agent-templates/*.tmpl`, `adapters/dsh/agents/*`, and
`adapters/dsh/agent-templates/*`); and the DSH `bin/opsx-dsh-worker` shim. Remove
the corresponding `_SPECS` entries from `scripts/generate-phase-agents.py` and run
`python3 scripts/generate-phase-agents.py --check` after regeneration; Claude
keeps `opsx-plan-author`, and DSH keeps authoring guidance. Delete runner-only
tests, goldens, fixtures, and the supervision, ship, DSH dispatch, and
usage-emitter tests, keeping only coverage that still describes a live contract.

Retain the offline pricing catalog (`lib/pricing/`) and offline metrics
aggregation (`lib/metrics/`) as independent utilities. This is deletion-adjacent,
not new feature work: `lib/metrics/aggregator.py` reads reservation totals from
the supervisor ledger, and that ledger is being deleted here, so the reservation
query (`_ledger_reservation_totals`) is removed and the affected metric is
reported as not reported. `lib/orchestrator/cost.py` is deleted with the package;
the pricing catalog and loader it wraps already live in `lib/pricing/`. No
behavior of the offline utilities changes apart from losing the deleted ledger
component, and tests cover the detached path.

Preserve `.opsx-plan/`, `.opsx-run/`, the recorded supervisor store paths,
adapter controller state, plans, archives, and OpenSpec history — existing data
is not converted, deleted, or migrated. The installed `plan_validator.py` module
and `opsx-validate` entry point are supported artifacts, not runtime artifacts,
and are retained. Remove retired installed artifacts through the inventory from
the previous change. Update `AGENTS.md`, `README.md`, operator workflow and
runbooks, core references, tests, and live specs, stating explicitly what is no
longer supported and why no compile or supervisor step is needed. Add no new
executor, ledger, scheduler, telemetry service, or compatibility alias.

Amend the specs named in the capabilities field. In `plan-run-observability`,
retire the telemetry-writing, usage-emitter sidecar and consumer, report,
dashboard, live-collection, and supervision-projection requirements, while
retaining the pricing catalog requirements and the offline read-only aggregation
requirements that operate on already-stored data. In `phase-agent-generation`,
retire the controller-round reviewer body. In `reviewer-corrective-handoff`,
retire the controller `last_review.fix_prompt` / `latest_fix_prompt`
persistence. In `adapter-model-configuration`, retire the remaining
`opsx-plan models` CLI, allowlist, and supervised-role requirements, and remove
every `opsx-plan` reference from `models.example.toml` — including its
`models init`, `models show`, `compile`, and `run` examples, its `doctor`
examples, and the `controller_variant` note. In `shared-orchestrator-installation`
and `universal-installer`, retire the autopilot unit, supervised-service
packaging, executable packaging, and the sample-plan deployment. In `plan-authoring-guidance`, replace the documentation
SHALL that describes `opsx-plan` / `opsx-run` with the native route. In
`dsh-adapter`, retire `Worker shim`, `Binary resolution`, `Model override via
generated patch`, `Reasoning variants`, `Generated patch accumulation is
bounded`, `Controlled dsh runtime environment`, `Implementer role instructions`,
`Reviewer role instructions`, `Archiver role instructions`, `Plan manifest
adapter defaults`, `Durable state file`, and `Core contract preservation`,
retaining only the authoring install and support requirements. In
`codex-cli-adapter`, retire `Implementer phase agent`, `Reviewer phase agent`,
`Archiver phase agent`, `Durable state file`, `Core contract preservation`, and
`Codex plans require the direct stage invokes`, retaining only the authoring
install and plugin-manifest requirements. In `claude-code-plan-authoring`, retire
the `opsx-run` single-change-loop clause and the shared `opsx-plan` / `opsx-run`
global install scenario from `Claude authoring is packaged for adapter and plugin
use`, retaining adapter and plugin authoring packaging and upstream per-change
routing. In `task-completeness-gates`, retire
`Supervised repair verdicts never self-certify completion` and `Supervised
completion reports pending manual tasks as an operator checklist` with their
supervisor references, preserving the native manual-marker, advancement,
reviewer, archiver, and implementer requirements. In `archive-commit-hygiene`,
update the adapter-consistency clause to drop the retired Claude, Codex, and
plugin archiver definitions, keeping the OpenCode one, and preserve the rest. In
`plan-handoff-gate`, remove only clauses referencing retired mechanics.

Sizing observation (advisory): three surfaces (runtime absence, the amended spec
corpus, and the extracted offline utilities), no pages or endpoints, about eight
acceptance scenarios, roughly fourteen tasks, and roughly 4000 expected production
changed lines (predominantly deletions).

**Out of scope:** Deleting or converting historical or user data; porting to a
non-OpenCode client; implementing native telemetry, reporting, or leaderboard
features; converting legacy state into an agent ledger; modifying upstream
OpenSpec; repairing the parked mixed-model leaderboard change.

**Success parameters:** `opsx-plan`, `opsx-run`, `opsx-watch-plan`,
`opsx-supervise`, `opsx-worker-exec`, `opsx-dsh-worker`, and the DSH dispatch
shim are absent from source and install, and every module listed above is gone
from `lib/orchestrator`; no supported installer installs them; no active spec,
command, or supported agent instruction requires the deterministic runtime,
compiler, manifests, supervisor, ship conductor, or controller-round reviewer;
`lib/pricing` and `lib/metrics` still load the catalog and aggregate offline
usage with no `lib.supervisor` import; native agents, permissions, tiers, gates,
review convergence, split materializer, handoff, and local-only Git rules still
pass their baseline tests. The retired controller vocabulary is gone from live
specs: `grep -rnE '\bmax_rounds\b|\bno_progress_streak\b|\bimplement_invoke\b|\breview_invoke\b|\barchive_invoke\b|\bopsx-dsh-worker\b' openspec/specs/`
returns no match outside explicitly historical or context-only notes, and the word
boundaries keep retained metric field names such as `max_rounds_exceeded` and
`no_progress` from over-matching. `grep -rnE '\bopsx-run\b|\bopsx-plan\b' openspec/specs/`
leaves no requirement that mandates a retired executable; every surviving match
is the authoring surface name (`/opsx-plan` or the `opsx-plan` skill) and its
justification is recorded in the change. `openspec/specs/codex-cli-adapter/`
retains only authoring/install and plugin-manifest requirements,
`openspec/specs/dsh-adapter/` retains only its authoring install and support
requirements, and `openspec/specs/claude-code-plan-authoring/` retains authoring
packaging without the `opsx-run` loop or the shared install scenario.

History holds against the baseline manifest recorded at the run's start (path,
size, sha256, and mtime for `.opsx-plan/`, `.opsx-run/`,
`openspec/changes/archive/`, and the resolved supervisor store path): the
manifest comparison proves no pre-existing entry in those locations was modified
or deleted. Because those paths are gitignored or outside the repository, this is
a manifest comparison, not a Git diff. New archive directories added by changes
1-6 and by this change are new entries and are allowed, and `.opsx-run/` is
ignored run state that may gain new sessions;
`git diff --diff-filter=MD <baseline> -- .opsx-plan .opsx-run openspec/changes/archive`
covers tracked paths in those locations only and must report no modified or
deleted tracked file there. The retired capabilities
(`durable-plan-supervision`, `orchestrator-module-layout`, `plan-operator-cli`,
`plan-watch-handoff-visibility`, `implementer-model-escalation`,
`finding-recurrence-detection`, `plan-git-delivery`,
`plan-driven-claude-code-execution`, `plan-driven-opencode-execution`, and the
remaining `plan-manifest-lifecycle` requirements) and the amended capabilities
(`plan-run-observability`, `phase-agent-generation`,
`reviewer-corrective-handoff`, `adapter-model-configuration`,
`shared-orchestrator-installation`, `universal-installer`,
`plan-authoring-guidance`, `dsh-adapter`, `codex-cli-adapter`,
`claude-code-plan-authoring`, `task-completeness-gates`,
`archive-commit-hygiene`, and `plan-handoff-gate`)
validate under `openspec validate --all --strict`; a clean reinstall produces no
retired OPSX artifact. The Python suite
(`python3 -m unittest discover -t . -s tests`) passes, and the deleted
`tests/opencode/test-opsx-usage-emitter.js` is absent and no longer referenced.

### Change: `reconcile-agent-first-documentation-and-verify-execution`

**Purpose:** Make operator documentation truthful and prove the agent-first
architecture end to end.

**Depends on:** `retire-legacy-execution-and-supervision-runtime`.

**Capabilities:** `conductor-delegation-contract`, `plan-handoff-gate`,
`plan-authoring-guidance`, `archive-commit-hygiene`, `phase-agent-generation` —
documentation and verification only; this change carries no spec delta and its
OpenSpec proposal declares `skip_specs: true`.

**Scope:** Reconcile `README.md`, `AGENTS.md`, operator documentation, runbooks,
core references, and `skills/opsx-controller/SKILL.md` to name one execution
authority. Document the two native modes, model configuration and its
precedence, the installer's authorization and cleanup behaviour, the preserved
history, the unsupported adapters, and the fact that worker-level token/cost
attribution may be unavailable. Remove or explicitly historicalise stale
contracts, and verify that active specs contain no retired requirement.

Audit the installed artifacts, then run controlled acceptance in disposable
repositories: one already-authored standalone change, and one multi-change
Markdown plan covering dependency order, a human gate with a stop and resume,
independent review with evidence-based closure, an accepted-content commit, and a
clean handoff record. Prove optional authorized split materialization with no
deterministic tooling on `PATH`. Verify upstream OpenSpec behaviour is unchanged.

Standalone top-level acceptance is recorded from a separate operator-run session,
because the conductor cannot spawn itself. The disposable multi-change plan run
is a second, separate operator-run session: that operator authors or selects the
plan, approves its human gate, and resumes it, because the conductor cannot spawn
a nested conductor or clear its own gate. This plan's own named-plan execution is
already evidenced by its archived changes and run ledger, so it is cited as
additional self-run evidence, not as a substitute for either operator session. Do
not add a nested-orchestrator test harness, a scheduler, or a soak.

Report any behavioural defect discovered during acceptance as a blocking finding
or an explicit follow-up item rather than silently changing orchestration
behaviour.

Sizing observation (advisory): one documentation surface, no pages or endpoints,
about eight acceptance scenarios, roughly nine tasks, and roughly 300 expected
production changed lines (documentation only).

**Out of scope:** New features; telemetry implementation; an arbitrary long-run
soak; changing acceptance policy or tier semantics; any spec delta.

**Success parameters:** A recorded standalone operator session drives one
already-authored change to archive with its review and clean-`HEAD` handoff
results. In a second operator-run session against a disposable repository, a
multi-change Markdown plan runs its changes in dependency order, stops at a human
gate, resumes after that operator's approval, closes a review round with evidence
naming how each blocker was proved closed, commits the accepted content, and
returns a clean-`HEAD` handoff record. Split materialization of an authorized
entry completes with no deterministic tooling on `PATH`, and the materialized
plan passes the installed `opsx-validate`. Fresh global and project installs
contain exactly the
retained inventory and no retired artifact, with `--verify` exiting zero and a
negative fixture exiting non-zero. `openspec validate --all --strict` passes and
`python3 -m unittest discover -t . -s tests` passes; no success parameter
requires the deleted usage-emitter node test.

## Recommended Sequence

Execute in the order the dependency edges encode, across explicit runtime
boundaries:

0. **Commit the plan (operator preparation, before the run).** The plan document
   is untracked today, and a plan-level handoff fails closed when a named plan is
   absent from final `HEAD`. Before dispatching change 1, the operator commits
   `openspec/plans/agent-first-architecture-overhaul-plan.md` locally with an
   explicit pathspec (no push) and records the resulting commit and blob id. That
   recorded plan entry is the accepted plan passed as `ACCEPTED_PLAN` for change
   1, and every later change inherits it. No agent in the run commits the plan:
   this is operator preparation before the run starts, not a dispatch under the
   archiver or repo-hygiene writer authority. Change 1's scope remains tests-only.
1. **Baseline and freeze.** Before any edit, record the current `HEAD` and
   baseline revision, the installed artifact inventory at global and project
   scope, and a known-good pre-cutover install that can be restored. Record a
   read-only baseline manifest — path, size, sha256, and mtime for every entry
   under `.opsx-plan/`, `.opsx-run/`, and `openspec/changes/archive/`, plus the
   resolved supervisor store path from `OPSX_SUPERVISOR_STATE_FILE` or its
   documented default. This manifest is the preservation proof: those paths are
   gitignored, sparsely tracked, or outside the repository, so a Git diff alone
   cannot show whether a pre-existing entry changed. Quiesce every legacy run:
   stop autopilot, the supervision service, and any in-flight `opsx-plan` run,
   and record their state. Do not restart the old runner later against a worktree
   where native writers are active.
2. **Phase 1 contract coverage** (`preserve-native-orchestrator-contracts`). No
   install, no regeneration, no behaviour change; tests only.
3. **Authoring dependency**
   (`replace-plan-compile-dependency-with-readonly-validation`). Land the
   validator source and its passing tests before any instruction source
   references it, in the same change; the installers do not install it until the
   inventory change. A single-change archive produces one commit at archive time,
   so "before" means ordered within the round, proven by the validator's tests
   passing before the instruction edits, not a separate commit. Then
   reinstall/regenerate and start a **fresh session** before using the updated
   authoring command, split requirement, or materializer verification, which read
   `scripts/opsx-validate` from the checkout until installation. A session that
   authored the change to those instructions does not see them.
4. **Model configuration** (`extract-runtime-independent-model-configuration`).
   Reinstall/regenerate, then verify resolution in a fresh shell with the
   deterministic executable removed from `PATH`, including a first run with no
   configuration file and a missing-role failure.
5. **Ship removal** (`retire-opsx-ship-conductor`), then native agent
   consolidation (`consolidate-native-agent-instruction-sources`), which also
   depends on the validator change because both edit the same agent bodies and
   generated files. Both are self-modifying: regenerate, run `--check`, reinstall,
   and open a fresh session between them so the consolidated bodies — not the
   pre-edit definitions — are what the next round runs.
6. **Install inventory** (`replace-legacy-installation-with-native-inventory`).
   Install into a scratch project and a scratch global prefix first, from both a
   fresh and an upgraded state, then perform the real upgrade. This is the step
   that installs `plan_validator.py` and `opsx-validate` and first proves
   out-of-checkout split revalidation. The installer is the last piece that must
   know about legacy paths; after it, no supported entry point depends on the
   runtime.
7. **Phase 3 gate.** The run stops before
   `retire-legacy-execution-and-supervision-runtime`; the gate does not clear
   itself. After the operator approves the irreversible removal, resume in one of
   two explicit ways: resume the latest named-plan run with `MODE: resume` and
   `HUMAN_GATES: none` as runtime inputs (leaving the plan frontmatter unchanged)
   so the orchestrator skips completed changes, authors, and drives the retirement
   change; or author the change through the upstream propose path and drive it as
   a standalone run with `START_CHANGE: retire-legacy-execution-and-supervision-runtime`
   (or `CHANGE` with no `PLAN`). `MODE` defaults to `new`, so a resumed run must
   name `resume` explicitly and a `new` run would restart from the plan rather
   than the checkpoint. The retirement change must not be authored or dispatched
   before approval, and
   `reconcile-agent-first-documentation-and-verify-execution` stays pending until
   the retirement change archives, because it depends on it.
8. **Retirement** (the gated change), then reinstall/regenerate, run the full
   suite, and start a fresh session before documentation and acceptance work.
9. **Documentation and acceptance**
   (`reconcile-agent-first-documentation-and-verify-execution`), executed in
   disposable repositories by two separate operator-run sessions — one standalone
   change and one multi-change plan whose gate that operator approves and
   resumes.

Rollback and recovery:

- Keep the known-good pre-cutover install (agent files, commands, skills,
  plugins, model configuration, and the pre-retirement runtime revision) available
  for the whole plan. Before the gated retirement, restoring it is the rollback;
  after it, recovery is a fresh checkout of the recorded pre-retirement revision.
- Roll back by reverting the change's local commit and reinstalling from the
  restored tree, not by hand-editing installed files.
- Reinstalling an older tree over a newer one is an explicit recovery action, not
  a background repair: it must be followed by `--verify` and a fresh session.
- Never resume a quiesced legacy run after native writers have touched the same
  worktree; reconcile from the recorded state and re-run from the native path.

## Overall Completion Criteria

All sixteen hold together; a partial set is not completion.

1. **One execution authority.** The OpenCode `opsx-orchestrator` is the only
   plan-level and change-level execution authority in the repository.
2. **Two modes, Markdown only.** A named Markdown plan and a standalone
   already-authored change both run with no compiled manifest, no TOML, and no
   compile step.
3. **No deterministic plan runtime.** `opsx-plan`, `opsx-run`, the compiler,
   manifest tooling, autopilot, and the watcher are absent from source and from
   install.
4. **No supervised-service runtime.** `lib/supervisor`, the supervision modules,
   the service unit, the four supervised agents, and `opsx-worker-exec` are
   absent from source and from install.
5. **No separate conductor.** `/opsx-ship` and every compatibility alias are
   gone, with no retry loop, store routing, or mandatory verification stage
   carried over.
6. **Small, purposeful surface.** Eight native agents, two public skills
   (`opsx-controller` and the authoring `opsx-plan` skill), and the authoring
   command; no parallel or duplicate agent set, and no execution agent outside
   OpenCode.
7. **Canonical instruction sources.** Each retained role has one canonical
   client-neutral body, rendered by the single generator, with a drift check that
   fails on a hand edit; `core/phase-agents/reviewer.md` is gone with the
   controller-round reviewer.
8. **Explicit adapter boundaries.** OpenCode is the supported execution adapter;
   Claude and Codex keep qualified authoring surfaces (Claude `opsx-plan-author`
   and the authoring skills, Codex authoring plugin surfaces); DSH keeps authoring
   guidance only and its execution is unsupported and documented as such.
9. **Native semantics intact.** Stage set, tier precedence, human gates,
   single-writer discipline, fresh independent review, stable blocker identity,
   optional split authority, archiver content proof, six-field ledger, and the
   handoff record behave as the baseline coverage pins them.
10. **Model configuration without the runner.** The required native roles resolve
    with no deterministic executable on `PATH`: precedence is repository
    `[adapters.<adapter>]`, user `[adapters.<adapter>]`, repository `[defaults]`,
    user `[defaults]`, then the ambient environment. With no configuration file,
    a first run seeds only the four base roles from `OPSX_*_MODEL` /
    `OPSX_*_VARIANT` and succeeds only when all four are supplied; with neither a
    file nor the environment it fails closed with an actionable message. An
    existing configuration is never rewritten, and an existing four-role
    configuration resolves unchanged.
11. **No new telemetry layer.** Observability stays optional and passive; no
    scheduler, ledger service, usage-emitter sidecar, or leaderboard is added, and
    unavailable worker-level token/cost attribution is reported as `not reported`
    rather than estimated.
12. **Run-state semantics preserved.** `.opsx-run/` remains the run ledger
    location with its existing ignore behaviour and checkpoint/event files.
13. **OpenSpec stays authoritative.** Upstream OpenSpec and the per-change
    propose/apply/archive paths are untouched, and changes are still authored and
    archived through them.
14. **No stale requirements.** No live requirement under `openspec/specs/` and no
    supported command, agent instruction, or installer requires the deterministic
    runtime, compiler, manifests, supervisor, ship conductor, or DSH execution;
    `openspec validate --all --strict` passes. The parked
    `fix-mixed-model-leaderboard-attribution` change is knowingly left as a
    follow-up: it is not archived, may reference retired CLI commands, and is not
    evidence of a live requirement.
15. **Installed state matches the source.** Global and project installs, fresh
    and upgraded, contain every supported artifact and no retired OPSX artifact;
    modified or foreign files at a retired path whose cleanup this change
    introduces are reported rather than deleted, and the inherited exact-path
    cleanup recorded in the installation change's Scope remains as the archived
    changes left it.
16. **History preserved.** Archived changes stay immutable, and the baseline
    manifest recorded at the run's start (path, size, sha256, mtime) proves no
    pre-existing entry under `.opsx-plan/`, `.opsx-run/`, `openspec/changes/archive/`,
    or the resolved supervisor store path was modified or deleted. Those paths are
    gitignored, sparsely tracked, or outside the repository, so this is a manifest
    comparison; `git diff --diff-filter=MD <baseline> -- .opsx-plan .opsx-run openspec/changes/archive`
    covers tracked paths in those locations only and reports no modified or
    deleted tracked file. New archive entries, new ignored `.opsx-run/` sessions,
    and new installed artifacts are allowed; non-OPSX files are unchanged.

## Explicit Non-Goals

- Redesigning orchestration, the review loop, tier resolution, or the handoff
  contract.
- A replacement execution framework, scheduler, state machine, or compatibility
  shim for the retired runtime.
- Numeric review, dispatch, or corrective-round caps; a round-count-driven
  decision anywhere.
- Extra verification stages at `poc` or `phase`, or promoting fixture evidence to
  a higher tier.
- A telemetry service, cost-attribution pipeline, reporting dashboard, or
  leaderboard.
- Store migration, state conversion, or reinterpreting legacy supervisor records.
- Cross-client execution ports, including making Claude, Codex, or DSH execute
  plans.
- Mass deletion of historical plans, archives, run state, or user data.
- Repairing, rebasing, or otherwise touching the parked mixed-model leaderboard
  change.
- Upstream OpenSpec changes, including its command spellings or schema.

## Suggested Manual Gates

`human_gates` is authoritative for this model-level plan: the run stops before
`retire-legacy-execution-and-supervision-runtime` and reports the resume
instruction, and no later change whose dependency is gated starts in the
meantime. The gate requires explicit operator approval and does not clear itself;
the resume mechanics are stated in the recommended sequence.
