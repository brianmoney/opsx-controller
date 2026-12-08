# AGENTS.md

Repo-root guidance for automated agents (opsx implementer, reviewer, archiver)
and any coding assistant working in this repository.

## Project

`opsx-controller` is a portable OpenSpec controller workflow: a client-neutral
core contract (`core/`) plus client-specific adapters (`adapters/opencode/`,
`adapters/claude-code/`, `adapters/codex-cli/`, `adapters/dsh/`) and the plan
orchestrator (`orchestrator/opsx-plan.py`). Start from
`core/controller-contract.md`, `core/state-schema.md`, and
`core/phase-protocol.md`.

For implementation plans that feed `opsx-plan compile`, the single
client-neutral reference is `core/plan-authoring.md`. Plan-authoring agents
and operators should follow that document; adapter-specific surfaces should
point to it rather than restating authoring rules.

Two dispatch models coexist, and neither replaces the other:

- **Deterministic compiled dispatch** — `opsx-plan` / `opsx-run` sequence a
  compiled plan and dispatch the implement, review, and archive workers through
  the plan's stage invokes. A plan missing any of `implement_invoke`,
  `review_invoke`, or `archive_invoke` fails closed at load time.
- **Model-level conduction** — `opsx-orchestrator` reads a markdown plan directly
  and drives its changes in dependency order through the same workers. It also
  drives one standalone, already-authored change selected by slug
  (`START_CHANGE: <slug>`, or `CHANGE: <slug>` with no `PLAN`) with no compiled
  manifest and no mandatory split.

Plan-level orchestration is the controller's scope. Per-change propose, apply,
archive, and verify work belongs to upstream OpenSpec commands and skills, not
to a controller-owned per-change workflow: a standalone run consumes an
already-authored change and never authors, reconstructs, or infers it.

## Delegation: sub-agents are the default

Operators run expensive models in this repo, so primary-agent tokens and
context are the scarce resource. **Delegate by default, not as a last
resort.** Do the cheap thing (hand off) unless a task genuinely needs the
primary model's context. Push work down with the client's Task/sub-agent
facility:

- **Code exploration and search** — finding files, tracing symbols, mapping
  call sites, answering "where/how does X work" — belongs to a cheap
  exploration sub-agent (e.g. `explore`/`general` under opencode). Ask for a
  concise synthesis, not raw file dumps, so only the answer enters the
  primary context.
- **Minor, well-scoped tasks** — single-file edits, mechanical refactors,
  running tests/formatters, boilerplate — belong to a coding sub-agent (e.g.
  `coder`).
- **Controller rounds** — the `opsx-implementer`, `opsx-reviewer`, and
  `opsx-archiver` sub-agents are the intended delegation boundary for one
  OpenSpec round; invoke them rather than performing their work inline.
- When a task splits into independent pieces, fan out several sub-agents in
  one message and aggregate their results instead of serializing them
  through the primary model.

Keep in the primary context only the decisions and synthesis that require
it.

## Validation

- Tests: `python3 -m unittest discover -t . -s tests` and `node
  tests/opencode/test-opsx-usage-emitter.js`, both from the repository root
  (run both suites for orchestrator or adapter changes; both are
  stdlib/runtime only, so no repo `.venv` or `node_modules` is required). A
  new test package needs an `__init__.py` or discovery skips it silently.
- OpenSpec: `openspec validate <change> --strict` for a single change, or
  `openspec validate --all`.

## Phase-agent authoring and generation

Every generated role's instruction body is authored once at
`core/phase-agents/<role>.md`. Adapter frontmatter, TOML keys, and
client-specific steps live in `<distribution>/agent-templates/opsx-<role>.*`
templates, each with a single `{{phase_body}}` placeholder.

The role set is per distribution: the five non-OpenCode template families
render the three controller-round phases, and the OpenCode family renders those
three plus the six native roles (`orchestrator`, `change-writer`, `review`,
`integration-auditor`, `repo-hygiene`, `split-materializer`). That is nine
canonical bodies, twenty-one templates, and twenty-four committed outputs.

Never hand-edit a rendered `adapters/*/agents/opsx-*` or
`plugins/opsx-controller/agents/*` file: edit the canonical body or template and
run `python3 scripts/generate-phase-agents.py`. Use
`python3 scripts/generate-phase-agents.py --check` to detect drift;
`tests/adapters/test_generated_phase_agents.py` fails when committed outputs
are stale.

## Plan-level agent set (OpenCode)

The OpenCode agents `opsx-orchestrator`, `opsx-change-writer`, `opsx-review`,
`opsx-integration-auditor`, `opsx-repo-hygiene`, and `opsx-split-materializer`
complement the controller-round `opsx-implementer`/`opsx-reviewer`/
`opsx-archiver` set. Their instruction bodies live under `core/phase-agents/`
and are rendered to the OpenCode agent files by
`scripts/generate-phase-agents.py`:

- `opsx-orchestrator` is the plan-level conductor. It holds no shell or edit
  capability and drives a markdown plan change-by-change, dispatching the change
  writer, the implementer, a fresh reviewer, the archiver, and then the handoff
  record. It drives every change outside the resolved human-gate set end-to-end —
  authoring, implementation, scoped fixes, evidence disposition, local commits,
  and whether the next change's authoring may start — and records each decision
  with its basis. One cohesive feature is one node by default; it holds the
  finding classification and the fix-while-narrowing rule, not a round budget. It
  does not ask the operator for an internal repository, evidence, commit, or
  intake decision.
- `opsx-change-writer` authors or amends exactly one change's OpenSpec artifacts.
  It records an **advisory** sizing observation first, enumerates the acceptance
  surface (error taxonomy, scope/registry cases, cache invariants, parity checks,
  guards) before writing, and proposes a split only when the work is genuinely
  orthogonal or must roll back independently. It does not implement source,
  archive, or commit.
- `opsx-review` is the generic read-only reviewer with acceptance tiers,
  findings dispositions, and reviewer-owned coverage. A **fresh independent**
  reviewer is dispatched every round; it reviews a frozen diff bound to the exact
  reviewed revision or immutable accepted candidate. The first review is
  full-scope; each re-review covers the corrective diff plus its regression
  surface. It reports a coverage `scope` (`current-slice` or `adjacent`),
  classifies every finding `introduced_by_diff` / `adjacent_scope` /
  `pre_existing`, and judges only the change's accepted success parameters. Its
  report is the **single** coverage and inventory record: the orchestrator
  references it and never generates a matrix or copies the `coverage[]` array.
  It also inspects and adjudicates the persisted-field inventory row by row
  (`validated`, `corrected`, `missing`, `unverified`), returns a
  gate-producing blocking finding when an accepted-surface row is missing, and
  its adjudicated rows are passed forward as `FIELD_INVENTORY`. It carries no
  plan-specific paths or requirements.
- `opsx-integration-auditor` is the fresh, read-only **release** handoff auditor.
  `poc` and `phase` use the archiver's clean-`HEAD` record instead; the auditor
  is dispatched only at `release`. It proves or disproves reproducibility from
  the committed repository state and never edits, stages, commits, pushes, or
  archives. Its only product is the machine-readable report with exactly
  `status`, `checks`, `blockers`, and `next_action` — no shadow verdict. It runs
  nine checks (no perf-script check) and binds each check to the verified `HEAD`
  in its own evidence. It checks `local-only-delivery` rather than a pushed
  branch, treats an unauthored next change as expected, and reports an evidence
  gap as a bounded `repair-evidence` repair or an `unqualified` carry-forward
  record instead of an operator decision. It quotes an operator statement once
  where it affects a decision, proves claims from content and `HEAD` rather than
  self-report, and never waives a hard content check. A planned-slug collision is
  a plan-level `resolve-slug-collision` repair when the occupant is a plan change
  or declared dependency; an out-of-plan occupant is an `operator-decision` stop.
- `opsx-repo-hygiene` is the scoped handoff writer. It commits exactly the
  accepted implementation pathspecs the record names, ignores run-local state,
  and repairs handoff-blocking evidence. It accepts recorded operator authority
  for the commit it names and reuses recorded evidence, while still refusing a
  wider pathspec. It repairs in phases: a safe baseline commit (accepted source,
  the plan, the `.opsx-run/` ignore entry) that proceeds even while an evidence
  question is still open, then a bounded evidence phase that preserves historical
  originals byte-for-byte. It refuses to invent scope, never changes product
  behavior, and amends only a commit it created in the current round while that
  commit is still `HEAD`.
- `opsx-split-materializer` is the single authorized writer for a plan split,
  whether it comes from an exact `split_authorizations` entry or from a
  plan-permitted unpreauthorized split the standard change-writer authored to
  authorization-equivalent exactness. Split machinery is optional and precise
  when used. It freezes a restorable donor (identity, source and evidence hashes,
  lineage), revises the tracked plan to contain only the chosen child nodes,
  rehomes only the authorized unaccepted candidate paths, binds a local commit,
  and verifies the compiled node/edge set. It does not archive or spec-sync the
  parent, change the acceptance or phase tier, gates, human boundary, trust
  posture, or archived work, reuse parent checkmarks as child acceptance, or
  push. A split with neither an exact authorization nor a cited plan permission,
  or with no available materializer, fails closed for that split, and the
  orchestrator records the proposed re-scope/authority decision and narrows or
  carries the remainder forward.

`opsx-implementer` carries both the original controller-round contract and a
plan-orchestrator mode; the mode is selected from the input fields. Keep the
controller-round contract intact when editing that canonical body. In plan mode
it implements in risk order — scope/registry validation, error taxonomy, cache
invariants, freshness, then page/UI and polish — verifies each step with the
change's exact focused tests, and returns the field inventory (field, source,
trust class, boundary, control, regression) for every persisted field that flows
into a rendered, templated, or wire surface.

All six are OpenCode-only today: their bodies are authored once under
`core/phase-agents/` and rendered to the OpenCode agents, so edit the canonical
body rather than an agent file. Porting them to the other adapters is a separate
decision; do not hand-edit their installed copies under
`~/.config/opencode/agents/`.

Autonomy is scoped, not blanket. The orchestrator's stop list for a plan run is
the optional `human_gates` plan-frontmatter list of exact change slugs, resolved
as an explicit `HUMAN_GATES` input first, then the frontmatter list, then empty;
an explicit value replaces the frontmatter list rather than merging with it, and
an unknown slug is a fail-closed authoring defect. The orchestrator stops before
a gated change, reports the resume instruction, and does not start a later
change whose dependency is gated. `human_gates` is a **model-level plan field**
read by `opsx-orchestrator`, distinct from the **compiled-manifest
`pause_before` gate** consumed by the deterministic `opsx-plan` / `opsx-run`
controller: a plan may use both, neither substitutes for the other, and
`human_gates` adds no manifest key and needs no compile change.

Plan sizing and split authority are explicit but advisory. One cohesive feature
is one node by default. The orchestrator records an advisory sizing observation
(named surfaces, pages/endpoints/routes, acceptance scenarios, tasks, and expected
production diff around 1000 changed lines); those counts are observations, never
gates. The only split triggers are genuinely orthogonal capabilities or
independent deploy/rollback units. Optional split machinery remains exact when
used, never required for an ordinary single change or plan. A plan may declare a
per-node `**Acceptance:**` override; it applies to that node only and never
lowers a mandatory gate. Plan acceptance defaults to `poc`, and `poc` and `phase`
run the same stages and archive handoff.

Split authority is not implicit in general autonomy, a reviewer verdict, a
passing audit, or a supervisor role. A split is permitted only from an exact
`split_authorizations` frontmatter entry naming the parent, exact child slugs,
child dependencies, an obligation map that gives every parent obligation to
exactly one child, and an aggregate exit, or from the plan's own split rules
under the `opsx-split-materializer` writer. `split_authorizations` is model-level
plan data read by `opsx-orchestrator`, not a compiled-manifest key or
conditional DAG; selecting it revises the tracked plan so it contains only the
chosen nodes. With neither an exact authorization nor a cited plan permission,
or without an authorized materializer, the orchestrator records a proposed
re-scope/authority decision in the ledger and narrows or carries the remainder
forward instead of stopping.

There is no mandatory compile for a standalone model-level change. The approved
standalone path is a configured `opsx-orchestrator` invocation with
`START_CHANGE: <change-id>` — or `CHANGE: <change-id>` with no `PLAN` — which
drives one already-authored change by slug with no compiled manifest and no
mandatory split, honors the resolved human-gate set, and defaults the acceptance
tier to `poc` with an optional explicit tier that never lowers a mandatory gate.
`opsx-run` remains the deterministic single-change controller entrypoint, not
the model-level standalone route. There is no per-change conductor command, so
no standalone form is routed to one.

### Fix while narrowing, review, and evidence

A review that finds a blocking `introduced_by_diff` defect earns a scoped fix.
The initial review is not a fix round. After the fix, a fresh review compares the
new blocking set with the previous one by stable blocker identity:

- empty set — archive;
- a proper subset of the previous set with evidence naming how each closed
  blocker was proved closed — continue with another scoped fix;
- no shrink, a new blocker, a renamed blocker, a split blocker, or a downgraded
  blocker — stop, report the residual blockers, their evidence, and the operator
  options;
- no longer acceptable — stop rather than widen scope.

An operator MAY explicitly authorize more fix rounds for one change; the
authorization is per change, recorded once, and never inherited. There is no
`cap_override`, no numeric review or dispatch cap, and no corrective-budget
inheritance. One runaway guard is a genuine wall-clock limit on the run — the
optional `BUDGET` value, or a plan budget when it names one — independent of
corrective rounds and dispatch counts. When that limit is exceeded, stop and
report the residual work and operator options. There is no unchanged-diff rule
and no numeric corrective or dispatch cap standing in for it. A clean node's
six-dispatch / two-cycle profile is an observation, not a gate.

Every finding is classified before another fix: `introduced_by_diff` is the only
class that earns one, `adjacent_scope` becomes a proposed new slice or a
follow-up, and `pre_existing` is a carry-forward item. `unknown` is adjudicated
from evidence first and never earns a fix on its own. A current-slice finding
that an earlier round could have established from the same evidence is a reviewer
process defect, not a reason for another round.

The implementer returns the field inventory for every persisted field that flows
into a rendered, templated, or wire surface. The fresh reviewer independently
inspects the actual diff, validates or corrects every row, discovers rows the
implementer omitted, and adjudicates each as `validated`, `corrected`, `missing`,
or `unverified`; it never echoes a secret value. A `missing` row on the accepted
surface is a blocking finding in the dispatched tier's terms, not an advisory.
The reviewer owns coverage and returns the single coverage record; the
orchestrator does not generate or supply a matrix, and it references the
reviewer's report rather than copying the `coverage[]` array into the ledger or
the final report. The reviewer's adjudicated inventory is passed forward as the
next round's `FIELD_INVENTORY`.

Bookkeeping never warrants a record-only dispatch. Record one six-field row in
the stage reply — change, stage, dispatch, gate result, evidence path, next
action — plus prose for a decision and its basis. Do not dispatch a ledger
writer, and do not batch record-only events into a separate write. An operator
statement that affects a decision is quoted once; there is no attestation
schema. It cannot make a false repository claim true, waive a hard content
check, or widen accepted scope. An idle session marker does not interrupt a
live, in-flight child: do not log a stale-idle marker; keep waiting.

Evidence is paths, git object/`HEAD` identities, commands, exit codes, and
counts; a hash is used only for out-of-git or cross-host proof. Usage accounting
is optional: report observed tokens/cost or say `not reported`, and never pad a
missing measurement with `$0`.

**Precedence.** Controller capability specs set the floor for a plan run. An
accepted plan MAY tighten that floor — adding a gate, narrowing a change's
scope, or raising an evidence bar — but SHALL NOT loosen it: no lowered mandatory
gate, widened surface, removed gate, weakened stop condition, or weakened hard
handoff check. Plan silence leaves the controller rule in force; a loosening
provision is void for that run and recorded as plan drift.

### Tier-4 safety floor

Every mode and tier holds the same floor: a credential or token disclosure always
blocks and is never quoted; a pre-existing disclosure does not automatically
expand scope; claims are proved from content and `HEAD`, not self-report; no push,
pull request, merge, or amend without explicit operator authority; human gates
are preserved; a post-archive finding is a carry-forward item and never reopens
the archive; an operator statement cannot waive a hard content check.

Delivery is local. Commits and amendments are made through `opsx-archiver` and
`opsx-repo-hygiene` on the local branch: no push, no remote branch, no pull
request, no merge, and no no-push waiver. A configured upstream, if one happens
to exist, is informational and changes nothing.

A finding discovered after archive is a carry-forward item, never a reopened
change. Record the originating archived change, the current change, the locus
(`path[:symbol]`), observed and required behavior, evidence, impact,
`blocks-later-change`, and disposition. Do not reopen the archived change, edit
its archived delta, or insert an unplanned follow-up change mid-plan; report the
remaining follow-ups once the plan's orchestrator-owned changes finish.

### Handoff: archiver record at poc/phase, audit at release

A change is not complete when it is archived; it is complete when the next change
can start reproducibly from `HEAD`.

At `poc` and `phase`, the archiver returns a clean-`HEAD` record: the verified
final `HEAD`, the immutable accepted revision or tree/diff identity, the
explicit non-empty `implementation_paths`, and per-path content proof for each
accepted source path and for the plan when one is named. Content proof is the
accepted tree entry — path, mode, type, and blob identity, or an intentional
deletion — compared byte-for-byte with the same path at final `HEAD`; path
existence or ancestry alone is not proof. The reviewer records the accepted
per-path proof from the actual artifacts, and the archiver, orchestrator, and
release auditor compare it to the verified final `HEAD`. The clean-`HEAD` record
also carries the tracked worktree status measured at that same final `HEAD`.
The orchestrator verifies the exact revision. There is no verification-only
dispatch at these tiers. A named plan absent from final `HEAD`, or present with
content different from the accepted plan, blocks; a standalone run with no plan
named has no plan-at-`HEAD` requirement and never falls back to a different
plan. Already-committed accepted source in an ancestor is allowed without amend
or re-commit, provided final `HEAD` contains the reviewed versions and lineage;
the accepted paths are still listed and still proved. A frozen uncommitted
candidate is accepted through a reproducible per-path snapshot identity (a
recorded blob id and diff identity at `BASE`, or a tree object) without
requiring a pre-commit, and any different revision or content is rejected. The
record fails closed when the implementation set is omitted or empty while
source differs from the archive parent, when content is missing, uncommitted,
or changed, or when the archive names only artifact paths without an explicit
source record (unless a genuinely artifacts-only change is expressly scoped as
such).

At `release`, a fresh `opsx-integration-auditor` independently reads the same
facts at `HEAD`. It runs nine checks — `tracked-tree-clean`,
`source-manifest-at-head`, `plan-at-head`, `archive-commit-implementation-paths`,
`run-state-ignored`, `evidence-at-head`, `next-change-readiness`,
`local-only-delivery`, and `fresh-checkout-checks` — and returns exactly
`status`, `checks`, `blockers`, and `next_action`. A blocked audit goes to
`opsx-repo-hygiene` only for the repository repairs it names, never for a
plan-reachable `resolve-slug-collision` blocker, which the orchestrator resolves
at plan level with no repository mutation. An out-of-plan slug occupant is an
`operator-decision` stop. A fresh audit follows a repair.

The report proves reproducibility from `HEAD`: clean tracked tree measured at
the verified `HEAD`, every accepted source path and the named plan present at
`HEAD` with the accepted tree entry (mode, type, blob) or intentional deletion,
the accepted revision in lineage when it is a commit, the archive lineage
carrying the explicit implementation paths, `.opsx-run/` ignored, evidence
manifests read from `HEAD`, local-only delivery, and a fresh checkout that can
run the focused checks plus `openspec validate --all --strict`. An unauthored
next change is not an intake blocker; only a planned-slug collision or an unmet
dependency fails `next-change-readiness`.

The verified handoff result is part of the orchestrator's run ledger, definition
of done, and final report. The orchestrator SHALL NOT report "no open blockers"
while the handoff is not ready, and SHALL NOT report a bare shadow verdict: the
release `status` is derived from `checks`.

An archive-only commit — an archive move plus synced specs with zero
implementation paths, while accepted source remains outside `HEAD` — is not
handoff-ready and is not completion. An operator waiver to archive without
committing source is recorded verbatim and is a **stop**, not a handoff: the next
change starts only after the operator grants new authority to commit and a fresh
handoff verification passes. Post-archive work must not silently rewrite accepted
or prior source.

## Archived change history is tracked

`openspec/changes/archive/` is **tracked** in this repository and SHALL NOT be
re-ignored. Archived change directories are the durable record of what changed,
why a requirement was removed, and what the migration path was —
`openspec/specs/` keeps only the post-change requirements, so that text exists
nowhere else and a fresh clone cannot recover a record that was never committed.
Every newly archived dated directory is staged and committed with its
`archive(<change>):` commit, and that commit is required evidence of completion.

The run-state ignores are `.opsx-run/` (per-run controller state) and
`.opsx-plan/` (machine-local model configuration). They are ephemeral and stay
ignored; archives are history and are not. The regression guard is
`tests/test_archive_tracking_policy.py`: re-adding the ignore rule or leaving a
retained archive file untracked turns that suite red, and nothing in the runtime
would notice, because the shipped gates branch on the ignore rule instead of
rejecting it.

`f44cb3a` (2026-07-26) gitignored this tree and deleted 31 archived changes /
152 files in the same commit, on the rationale that "new archives stay local".
That trade-off is reversed here. Those 31 dated directories are recoverable from
`f44cb3a^` (`git show f44cb3a^:openspec/changes/archive/<date>-<change>/proposal.md`
still reads one in full), but they are **not** in `HEAD` and this change does not
restore them — restoring them is a separate decision.

## Maintainer Notes: deploy after every change

This section applies to the maintainer's own machine, after a change has
merged to `main`. It is not part of what a PR needs to satisfy, and a
contributor working in their own checkout should not run these installers.

The commands, agents, and orchestrator that actually run **on the
maintainer's machine** are the **installed** copies under
`~/.config/opencode/` and `~/.local/bin/`, not the files in this repo.
Editing the repo does **not** change the maintainer's runtime behavior until
they re-install. A merged change can look "done" in git while stale code
keeps running locally.

**After merging any change that touches `adapters/`, `orchestrator/`,
`plugins/`, `skills/`, or `scripts/`, the maintainer re-runs the
installer(s) to deploy it:**

```bash
bash install.sh --global --verify
```

The repo-root `install.sh` is the single reinstall step: it installs every
adapter (opencode, claude-code, codex-cli, dsh) and the shared orchestrator
in one invocation. Adapter-specific re-runs remain available for a narrower
deploy, e.g. `bash install.sh --global --only claude-code --verify` or by
running an individual adapter installer directly (e.g.
`bash adapters/opencode/install.sh --global --verify`).

Any global installer now deploys the shared `opsx-plan` and `opsx-run`
executables (via `scripts/install-orchestrator.sh`), so a maintainer only
needs to rerun one installer — the installed runtime location is the same
regardless of which adapter deployed it. The same deploy covers the shipped
systemd **user** unit template `opsx-autopilot.service` (plus its drop-in
convention) as installed-but-disabled data. Enabling that unit
(`systemctl --user enable opsx-autopilot`) is a **separate operator step**:
the installer only copies files and never runs `systemctl` or enables a unit.

The orchestrator's implementation is split between the entrypoint
(`orchestrator/opsx-plan.py`) and the installed `lib/orchestrator/` runtime
package (see `orchestrator/README.md#source-layout`). Because of this, the
reinstall after an `orchestrator/` or `lib/orchestrator/` change is
**required, not merely recommended**: a stale installed runtime is missing
whole modules, not just running outdated logic, and commands like
`opsx-plan report` or `opsx-plan dashboard` fail outright — with a
diagnostic naming the missing package, per `opsx-plan doctor` — rather than
silently serving old behavior.

## Sandbox / filesystem discipline

Workers run headless under a sandbox that auto-rejects `external_directory`
access. Never search parent or external directories (e.g. do not `Glob`
`**/AGENTS.md` or read outside the repo root) — a rejected permission prompt
kills the worker before it can emit its result. Read exact, repo-relative or
`$HOME`-expanded paths and continue past any that do not exist.
