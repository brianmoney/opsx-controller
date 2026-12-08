# Design: track-openspec-archive-history

## Context

See `proposal.md` — Why. The state that shapes this design, measured at
`BASE_REV` `b3d8e82` with a clean tracked worktree:

- `.gitignore:25` is the single line `openspec/changes/archive/`, added by
  `f44cb3a` in a five-line block (a leading blank line, `.pytest_cache/`,
  `.opsx-plan/`, a blank separator, and the archive rule). `.opsx-run/` was added
  later at line 23 and is the only run-state entry that must survive.
- `f44cb3a` deleted 152 files across 31 dated archive directories in the same
  commit that added the rule, so those archives are absent from `HEAD` and
  therefore from every clone. They are **not** absent from history: `git show
  f44cb3a^:openspec/changes/archive/2026-06-03-add-codex-cli-adapter/proposal.md`
  reads one in full (verified). Restoring them to `HEAD` is an explicit
  non-goal of this change; see Risks.
- `92a16d5` force-added exactly one archived directory
  (`2026-12-06-fix-worker-permission-denial-reporting`, 7 files). It is ordinary
  tracked content: `git ls-files openspec/changes/archive` lists only those 7
  paths.
- On disk there are 46 dated directories and 295 files (251 `*.md`, 44
  `.openspec.yaml`; no binaries, no symlinks, no nested `.gitignore` or
  `.gitattributes`). 2.2 MB total; largest file 38 KB. 288 of those files are
  untracked, across 45 directories.
- The retained inventory is **not uniform**, and the back-fill does not make it
  so: all 46 directories carry `proposal.md` and `tasks.md`, 42 carry
  `design.md`, and 44 carry `.openspec.yaml`
  (`2026-09-12-define-supervision-ledger-contract` and
  `2026-10-11-add-opsx-ship-command` have no `.openspec.yaml`; four directories
  have no `design.md`). No missing artifact is fabricated or back-filled.
- Three of the dated directories were produced by the current plan run
  (`2026-12-06-preserve-native-orchestrator-contracts`,
  `2026-12-07-replace-plan-compile-dependency-with-readonly-validation`,
  `2026-12-07-extract-runtime-independent-model-configuration`).
- Three consumers already branch on the ignore state, all through
  `git check-ignore --no-index`:
  - `lib/orchestrator/groundtruth.py:42-60` (`archive_dir_ignored`);
  - `core/phase-agents/archiver.md` step 11 (rendered into
    `adapters/*/agents/opsx-archiver.*` and
    `plugins/opsx-controller/agents/opsx-archiver.md`);
  - `orchestrator/opsx-plan.py:1077`, `:1139` (`record_archive_evidence`,
    `verify_direct_archive_done`).
- Two handoff checks read the whole tracked + untracked status:
  - `adapters/opencode/agents/opsx-integration-auditor.md:189-201`, check 1
    `tracked-tree-clean`, runs `git status --porcelain --untracked-files=all`;
  - `core/phase-agents/archiver.md` step 17, which requires
    `git status --porcelain --untracked-files=all` to be clean at final `HEAD`.

## Goals / Non-Goals

**Goals**

- `HEAD` contains every archived change directory retained on disk, in one
  additive commit, so a fresh clone can read a retained archived delta with
  `git show HEAD:<path>`.
- The archival contract describes one behavior (tracked destination) with no
  conditional branch, no dead scenario, and no internal contradiction.
- The runtime consumers (`groundtruth.archive_dir_ignored`, the two
  orchestrator evidence gates) keep working without a code edit, by taking the
  tracked branch of the probe they already make. The archiver's step-11 probe
  needed no change of question, but its tracked branch needed an explicit staging
  action; see Decisions — D6.
- The decision is discoverable from the repository itself and guarded by a test
  that fails if the ignore rule returns, so re-adding it requires deliberately
  overriding a recorded policy and a red suite.

**Non-Goals**

- Restoring the 31 archived directories / 152 files deleted in `f44cb3a` to
  `HEAD`. They are recoverable from `f44cb3a^` — absent from `HEAD`, not from
  history — but restoring them is a separate, separately authorized change (see
  Risks). This change tracks only the archive tree that is retained on disk.
- Making the retained inventory uniform: four historical directories have no
  `design.md` and two have no `.openspec.yaml`. The back-fill adds what exists
  and nothing else.
- Any behavior change in the deterministic runtime (`lib/orchestrator/`,
  `orchestrator/opsx-plan.py`). None is needed; see Decisions — D5.
- Editing archiver agent bodies or their templates. They already handle both
  branches; see Decisions — D6.
- Restructuring the archiver workflow. This change adds one missing *action* to
  the existing decision branch — an explicit `git add` of the tracked dated
  destination — and regenerates the rendered copies; it does not rewrite the
  surrounding steps; see Decisions — D6.
- Editing `openspec/specs/codex-cli-adapter/spec.md`. Its archiver text becomes
  correct as written; see Decisions — D7.
- Editing `openspec/plans/agent-first-architecture-overhaul-plan.md`. Its
  `## Capability Ownership` row for `archive-commit-hygiene` names change 7 as
  the amend owner, which this standalone change now shares; recorded as an open
  question for the orchestrator instead.

## Exact edit set

Every file this change touches, and nothing else:

| File | Edit |
| --- | --- |
| `.gitignore` | Delete line 25, `openspec/changes/archive/`. One removed line, no other change. |
| `openspec/changes/archive/**` | 288 files across 45 dated directories added by the back-fill commit (data, not logic), alongside the 7 files already tracked. |
| `openspec/specs/archive-commit-hygiene/spec.md` | Replace the Purpose paragraph's gitignored framing with the tracked-destination framing. |
| `openspec/changes/track-openspec-archive-history/specs/archive-commit-hygiene/spec.md` | The delta: three `REMOVED`, four `ADDED`, one `MODIFIED` requirement (D9). |
| `orchestrator/README.md` | Lines 302-314: stop saying the gitignored branch applies "as in this repo"; name this repository as the tracked case. |
| `AGENTS.md` | New short section before `## Maintainer Notes: deploy after every change`: archives are tracked and SHALL NOT be re-ignored. |
| `core/phase-agents/archiver.md` | Canonical body: the tracked branch of step 11 gains an explicit staging **action** — step 13 issues `git add -- openspec/changes/archive/YYYY-MM-DD-<change>`, step 14 fails closed when that staging is absent — and step 8's allowed staged set lists the dated destination when tracked. Conditional probe retained as the decision mechanism. |
| `adapters/*/agents/opsx-archiver.*`, `adapters/codex-cli/plugin/agents/opsx-archiver.toml`, `plugins/opsx-controller/agents/opsx-archiver.md` | Regenerated by `python3 scripts/generate-phase-agents.py` from the canonical body. Never hand-edited. |
| `tests/test_archive_tracking_policy.py` | New file: the repository-policy regression guard (D10). Asserts the ignore rule is gone and the tracked archive tree matches the on-disk tree exactly. |
| `openspec/changes/track-openspec-archive-history/**` | This change's own artifacts (`proposal.md`, `design.md`, `tasks.md`, `README.md`, `.openspec.yaml`). |
| `openspec/changes/archive/<date>-track-openspec-archive-history/**` | The dated directory this change creates when it archives itself. |

Explicitly **not** in the set, each for a stated reason: `lib/orchestrator/**`
and `orchestrator/opsx-plan.py` (D5 — no runtime change needed);
`core/phase-agents/implementer.md`, `core/phase-agents/reviewer.md`, and every
other non-archiver phase body or template (D6 — only the archiver's staging
action is wrong); `openspec/specs/codex-cli-adapter/spec.md` (D7 — becomes
correct as written); every other `tests/**` path (no baseline test needs
changing — only the one new policy test is added, D10); `openspec/plans/**`
(G5 — the plan is not edited; its ownership row is an open question).

## Decisions

### D1 — Track the archive tree; keep run state ignored

**Decided:** delete `.gitignore:25`. `.opsx-run/` (per-run state) and
`.opsx-plan/` (machine-local model configuration) remain ignored. Archives are
history and are tracked by default, as in the standard OpenSpec layout.

**Rejected — leave the archive ignored.** This is the state the repository is
already in, and it makes the record unreadable from a clone: delta requirement
text, `REMOVED` reason/migration prose, and design provenance exist nowhere else
because `openspec/specs/` keeps only the post-change requirements. It also
leaves the `92a16d5` exception unexplained.

**Rejected — track only future archives.** This freezes the current 1-tracked /
45-untracked split in place: `HEAD` would keep a partial record, and the
existing 288 files would never be readable from a clone.

**Why the July 2026 rationale no longer holds:** `f44cb3a` optimized for how the
tree reads to a first-time visitor and paid for it with reproducibility. The
presentation concern is addressable with a short note (D8); a clone cannot regain
a record that was never committed to it, and no local file the clone does not
have can supply one. An agent-first workflow — where the next worker's context is
rebuilt from the repository — depends on the record being present.

### D2 — One additive commit carries the rule change and the back-fill

The `.gitignore` edit and the back-fill land in the **same commit**, in this
exact order:

1. Edit `.gitignore` (delete line 25) **first**.
2. `git add -- openspec/changes/archive` (288 additions; the 7 already-tracked
   files are unchanged and the add is idempotent for them).
3. `git add -- .gitignore`.
4. Inspect the staged set, then commit once with an explicit message.

**Why the order is fixed:** `git add` refuses an ignored pathset with "The
following paths are ignored by one of your .gitignore files", so the add cannot
precede the edit. Committing the edit alone, or committing it before the add,
leaves a worktree with 288 untracked in-repository paths: `tracked-tree-clean`
auditor check 1 fails, and archiver step 17's clean-tree requirement fails. Every
intermediate state that separates the two halves fails a hard handoff check,
which is exactly why they are one commit and not a "policy commit" plus a
follow-up.

**Rejected — bundle the back-fill into this change's archive commit.** The
archiver's staged-set inspection accepts only the change directory, synced specs,
the dated archive destination, and the named implementation paths. Bundling
would require passing 288 unrelated archived artifacts as
`IMPLEMENTATION_PATHS`, which would claim archived history as this change's
implementation and inflate the handoff content proof to 289 paths. A dedicated
commit keeps the archive commit's `implementation_paths` honest.

**Rejected — `.gitignore` negation entries** (`openspec/changes/archive/**` with
`!` exceptions) or `git add -f`. Both keep a rule whose only effect is to make
the tracked state depend on which paths were force-added — the exact
inconsistency being removed.

### D3 — The back-fill commit is data, not code

`git show --stat` on the back-fill reports 289 files changed: 288 archived
artifacts added plus `.gitignore`. Nothing is deleted, nothing outside
`openspec/changes/archive/` and `.gitignore` is in the pathspec, and the
repository grows by the on-disk 2.2 MB. The 7 files already tracked at
`92a16d5` need no special handling: they are already in `HEAD` with unchanged
content, so they appear in neither the add nor the diff, and the directory stops
being an exception.

### D4 — Forward behavior after this change

- A newly archived change's dated directory is staged **and committed** with the
  archive commit. It is no longer ignored, so leaving it unstaged is a defect,
  not a local-only artifact.
- The `archive(<change>):` commit becomes mandatory evidence. In
  `groundtruth.archive_dir_ignored` the probe
  `git check-ignore --no-index -q openspec/changes/archive/` now exits 1, so
  `verify_direct_archive_done` (`orchestrator/opsx-plan.py:1139`) fails a change
  whose archive recorded no commit, and `record_archive_evidence` (`:1077`)
  likewise requires one.
- This change archives itself under the new rule: its own dated directory is the
  first archive committed without a force-add.
- An archive that leaves its dated directory untracked now makes the archiver's
  step 17 clean-tree check fail, so the failure is immediate and local rather
  than discovered at the next audit.

### D5 — No runtime code change is needed, and here is the proof

- `lib/orchestrator/groundtruth.py:42-60` decides the archive-commit requirement
  from `git check-ignore --no-index -q openspec/changes/archive/`. `--no-index`
  answers purely from ignore rules, so a tracked legacy directory cannot mask
  the answer; the trailing slash makes the probe match a directory-only rule
  before the directory exists. After the edit the probe exits 1 → the function
  returns `False` → the commit is required. That is the intended new behavior,
  reached without editing the function.
- `tests/orchestrator/test_groundtruth.py:192`
  (`test_archive_dir_ignored_reports_ignore_rules`) and `:197`
  (`test_archive_dir_ignored_ignores_index_state`) build their own throwaway
  repository and write their own `.gitignore`, so neither reads this
  repository's ignore state and neither changes behavior.
- The archiver's step-11 probe needed no change of question: it already asks the
  same `--no-index` question, so the tracked branch is selected automatically as
  soon as the rule is gone. That branch's *action* was missing, which is a
  phase-agent authoring fix rather than a runtime fix — see D6. The runtime
  modules named above are untouched either way.

**Rejected — adding a `--tracked` flag or a config key** so the runtime could be
told the policy instead of asking git. It duplicates a fact git already answers,
and it would let a configuration disagree with `.gitignore` — the inconsistency
this change removes.

The same probe is why no runtime edit can *enforce* the policy after the fact:
`archive_dir_ignored` returns whatever git says, so re-adding the rule silently
restores the permissive behavior rather than failing. That gap is closed by a
test, not by the runtime — see D10.

### D6 — The archiver's decision branch existed; its staging action did not

`core/phase-agents/archiver.md` step 11 already asked the right question — "run
`git check-ignore --no-index -q openspec/changes/archive/`; if it exits 0 the
destination is gitignored — never stage … otherwise the destination is tracked,
and the moved directory belongs in the archive commit" — but the steps that act
on that answer only ever implemented the *ignored* half:

- **step 12** stages the change-directory deletion, not the destination;
- **step 13** enumerated "the rest of the explicit archive set: synced
  `openspec/specs/` files, and the implementation files from step 3" and closed
  with "never stage `openspec/changes/archive/YYYY-MM-DD-<change>/` when that
  destination is gitignored" — a prohibition with no matching instruction for the
  tracked branch;
- **step 14** failed closed on a missing deletion but not on a missing
  destination.

So the branch *decision* was correct and the branch *action* was absent. Under
the previous ignored policy that was harmless: there was nothing to stage. On the
tracked branch it is a real defect — a genuine archive would move the directory,
stage only the old deletion and the synced specs, and leave
`openspec/changes/archive/YYYY-MM-DD-<change>/` untracked, which step 17's
`git status --porcelain --untracked-files=all` clean-tree check would then fail.

**Decided:** edit the canonical body `core/phase-agents/archiver.md`, keeping the
conditional probe as the decision mechanism and making the action explicit:

1. step 8's allowed staged set lists
   `openspec/changes/archive/YYYY-MM-DD-<change>/` as a member **when that
   destination is tracked**, explicitly excluding it when gitignored, so the
   scope enumeration and the staging action agree;
2. step 11 additionally records which branch the probe selected;
3. step 13 stages the destination with its own explicit pathspec —
   `git add -- openspec/changes/archive/YYYY-MM-DD-<change>` — on the tracked
   branch, and explicitly forbids `git add -A`, `git add -u`, or a bare `git add`
   so unrelated worktree changes cannot be swept in; on the ignored branch it
   runs no add for that path at all;
4. step 14 fails closed when the probe found the destination tracked and the
   staged set contains no additions under the dated directory.

Then regenerate the rendered copies with
`python3 scripts/generate-phase-agents.py`; the six archiver renders under
`adapters/` and `plugins/` change, and `--check` stays green afterwards. No
rendered file is hand-edited.

**Rejected — leave the bodies alone and rely on the probe.** The probe answers
the question but no step consumes the answer, so a real archive under the new
policy silently produces an untracked destination. "The body takes the tracked
branch automatically" was a claim about the decision, not about the work.

**Rejected — a bare `git add` or `git add -A` in the staging step.** The
surrounding design depends on a narrow, nameable staged set so step 14 can fail
closed on anything outside it; an unscoped add would stage arbitrary dirty paths
and defeat that check.

### D7 — `codex-cli-adapter` needs no delta

`openspec/specs/codex-cli-adapter/spec.md:131` already requires the archiver to
"stage the change-directory deletion together with the dated archive directory
so the move is committed as one rename", and the success scenario at `:141`
requires "the archive commit contains both the change-directory deletions and
the dated archive directory". Under the current ignore rule that text is
unsatisfiable; under this change it is exactly true. Reading the surrounding
requirement (`:112-136`) shows nothing else in it references the ignore state,
so the file needs no edit and no delta. Editing it would also collide with the
plan's ownership: `## Capability Ownership` retires the Codex archiver phase-agent
requirement in change 7, so rewriting it here would create plan drift for a
requirement scheduled for removal.

### D8 — Make the policy discoverable, not just correct

`.gitignore` alone cannot record intent. Two short prose edits prevent the next
maintainer from re-adding the rule as "cleanup":

- `orchestrator/README.md:302-314` currently says the gitignored case applies
  "as in this repo". That sentence becomes false, so the branch is re-labelled
  as a non-default repository arrangement and this repository is named as the
  tracked case.
- A short section in `AGENTS.md` (inserted before
  `## Maintainer Notes: deploy after every change`) states that
  `openspec/changes/archive/` is tracked and SHALL NOT be re-ignored, that
  `.opsx-run/` and `.opsx-plan/` are the run-state ignores, and that the archives
  `f44cb3a` deleted are recoverable from `f44cb3a^` but are not in `HEAD` and are
  not restored by this change.

### D9 — The contract delta shape

`archive-commit-hygiene` keeps its still-relevant requirements (deletion
staging, pre-commit staged-set inspection, adapter consistency, implementation
scope, archive-only-not-completion) and changes these requirements:

| Requirement | Operation | Effect |
| --- | --- | --- |
| The archive destination is never staged or committed | REMOVED | Behavior fully inverts; reason and migration name the replacement |
| Archive-commit evidence follows the ignore status of the destination | REMOVED | Conditional gate replaced by an unconditional one |
| The archive commit includes the change-directory deletion | REMOVED | Its staged set and its no-commit branch change shape; two scenarios are premised on the ignore |
| The dated archive directory is staged and committed with the archive commit | ADDED | New behavior, with the step-11 probe scenario |
| An archive commit is required evidence of completion | ADDED | Missing or unreachable commit fails the change |
| The retained archive tree is tracked and readable from a fresh clone | ADDED | Durability for the tree on disk at back-fill time plus archives created after it; fresh-clone scenario, run-state exclusion, no completeness claim across artifact types |
| The archive commit includes the change-directory deletion and the dated archive destination | ADDED | Carries the tracked-check, the never-stage-a-nonexistent-deletion rule, and the clean-worktree scenario forward |
| The change directory is inside the explicit archive commit scope | MODIFIED | Dated archive directory becomes a scope member |

REMOVED + ADDED is used instead of RENAMED + MODIFIED, for two reasons. The
requirement *title* is part of the contract and the retired titles are now false,
and a `MODIFIED` block replaces the whole requirement, so OpenSpec refuses one
that omits an existing scenario — including
"Untracked change directory with nothing else in scope produces no commit" and
"Change-directory deletion is committed alone", both of which a tracked
destination makes untrue. Replacing the block states the new behavior once
instead of preserving two dead scenarios. Every still-live scenario from the
removed requirements — the deletion staging rule, the tracked check, the clean
worktree guarantee, the scope-narrowness guarantee — is carried forward verbatim
in intent into the added or modified block. The one still-live evidence-gate
scenario, `Tracked archive destination requires the archive commit`, is carried
into the added requirement under its existing title rather than dropped, so the
live scenario set in `openspec/specs/archive-commit-hygiene/spec.md` is preserved
exactly: the only scenarios that disappear are the ones whose premise (an
ignored destination, or a commit-free archive) the new policy removes.

Because OpenSpec ignores a delta's `## Purpose` for an existing capability, the
Purpose paragraph is edited directly in
`openspec/specs/archive-commit-hygiene/spec.md`, as the installed artifact
instructions prescribe.

### D10 — The regression guard is a test, not a runtime check

**Decided:** add `tests/test_archive_tracking_policy.py`, a stdlib `unittest`
module, as the accepted regression guard. It asserts, against this repository:

1. `git check-ignore --no-index -q openspec/changes/archive/` exits **non-zero**.
   A reintroduced ignore rule flips this assertion red.
2. `git ls-files openspec/changes/archive` lists exactly the same file path set
   as `find openspec/changes/archive -type f`, and its unique dated directories
   are exactly the same directory path set as `ls -d
   openspec/changes/archive/*/`. Set equality is asserted in both directions, not
   just equal cardinality, so a balanced substitution cannot pass. An incomplete
   back-fill — or a later archive left untracked — flips this assertion red.
3. In a throwaway repository where `.gitignore` contains
   `openspec/changes/archive/`, the same probe exits **zero**. This proves the
   probe in assertion 1 is sensitive to the rule rather than vacuously true, and
   mirrors the fixture pattern `tests/orchestrator/test_groundtruth.py` already
   uses (`test_archive_dir_ignored_reports_ignore_rules`).

**Why a test and not the runtime.** The runtime cannot detect the regression,
because it is designed to *branch* on the ignore state rather than reject it:
`lib/orchestrator/groundtruth.py:42-60` returns whatever
`git check-ignore --no-index` says, and an ignored destination makes a missing
archive commit merely optional again; `core/phase-agents/archiver.md:132-134`
(step 11) then instructs the worker never to stage an ignored destination. So a
re-added rule restores the pre-change permissive behavior silently — no gate
fires, no check errors.
Nothing inside `lib/orchestrator/` can distinguish "this repository chose
ignored" from "someone re-added the rule by accident", because that distinction
is precisely policy, not behavior. The test can, because it encodes this
repository's policy as an assertion.

**Why not a runtime policy flag.** See D5: a config key would duplicate git's
answer and could disagree with `.gitignore`, which is the inconsistency this
change removes.

**Cost.** One file, no new dependency: it runs inside the existing
`python3 -m unittest discover -t . -s tests` suite, makes a handful of `git`
calls, and builds one throwaway repository for the sensitivity check. It does not
touch the shipped runtime, so `scripts/generate-phase-agents.py --check` is
unaffected.

## Risks / Trade-offs

- **Repository size** → +2.2 MB on disk for 295 files, of which 288 are new.
  Negligible against the existing tree, and it grows only as changes are
  archived.
- **History immutability** → the back-fill is additive: one commit, no amend, no
  rebase, no filter, no force-push. `92a16d5` and `f44cb3a` stay exactly as they
  are, so the old exception remains auditable as history rather than being
  rewritten away.
- **The `f44cb3a` deletion stays un-restored** → 31 archives are absent from
  `HEAD` and from every clone. They are recoverable from `f44cb3a^`, so this
  change's non-goal is a scoping decision, not a claim of unrecoverability. A
  future change may restore them from that commit, on separate authorization.
- **A future maintainer re-adds the ignore rule** → mitigated by D8's `AGENTS.md`
  note and the corrected `orchestrator/README.md` branch, and **caught by the
  repository-policy test (D10)**. It is a *silent* policy regression that the
  runtime tolerates, not one that fails loudly: `groundtruth.archive_dir_ignored`
  (`lib/orchestrator/groundtruth.py:42-60`) follows `git check-ignore --no-index`,
  so an ignored destination makes a missing archive commit merely optional again,
  and `core/phase-agents/archiver.md:132-134` does not stage an ignored
  destination. The new tracked-history requirement and the unconditional
  archive-commit requirement are contradicted by that state, but nothing in the
  shipped runtime detects the contradiction; only the policy test does.
- **The back-fill is incomplete** (a directory or file left untracked) → the same
  policy test's path-set assertion fails, and task 1.4's `git ls-files` vs `find`
  comparison fails before the commit, so an incomplete back-fill cannot be
  reported as done.
- **A large review surface** → the review is deliberately split: 289 data paths
  carry no logic and are verified by counts and spot reads (`git show HEAD:<path>`),
  while the behavior lives in seven small files (`.gitignore`, the archived
  Purpose, the delta, `orchestrator/README.md`, `AGENTS.md`, the canonical
  `core/phase-agents/archiver.md` body plus its generated renders, and the D10
  policy test).
- **Working-tree archives could encode local-only content** → the back-fill
  publishes everything currently on disk, including any run-specific paths a
  worker recorded. The archive tree is inspected for absolute paths, secrets, and
  non-Markdown content before the commit; the only non-Markdown files are 44
  `.openspec.yaml` schema markers, and no credential surface exists in these
  artifacts.

## Migration Plan

1. Back-fill commit (D2): `.gitignore` edit plus 288 archived files, one commit,
   verified to touch nothing else.
2. Behavior/doc edits: archived Purpose paragraph, the delta, the
   `orchestrator/README.md` branch, the `AGENTS.md` policy note, and the
   canonical archiver body's missing tracked-branch staging action plus its
   regenerated renders (D6).
3. Repository-policy test (D10): added after the back-fill so it is green on
   arrival, and red from then on for exactly the two states it guards — a
   reintroduced ignore rule, or an archive tree that is not fully tracked.
4. This change's own archive proceeds under the new rule and must produce a
   reachable `archive(track-openspec-archive-history):` commit whose staged set
   contains its dated directory — the first proof that the tracked branch works
   end-to-end.

Rollback, if the decision is reversed later, is a fresh `git rm -r --cached`
plus re-adding the ignore rule in a *new* commit; nothing here requires rewriting
the back-fill commit. That reversal would immediately violate the new
tracked-history requirement, and it turns the D10 policy test red — which is the
intended coupling and the only automated signal, since the runtime branches on
the rule rather than failing.

## Acceptance Surface

Enumerated before authoring, and mirrored by the delta scenarios and the tasks.
Proportional to a policy-and-artifacts change: there is no new endpoint, no UI
route, and no cache.

**Error taxonomy / terminal states**

- E1 — the ignore rule survives the edit, or is re-added later: `git check-ignore
  --no-index -q openspec/changes/archive/` exits 0 and the tracked branch is never
  selected. The runtime does **not** error on this — it branches on the probe — so
  the state is detected by task 1.1 and by the D10 policy test; the change is not
  done while it holds.
- E2 — `git add` is attempted while the rule is live: it exits non-zero with
  "paths are ignored"; the ordering in D2 forbids this.
- E3 — a staged path outside `.gitignore` and `openspec/changes/archive/`:
  abort, do not commit.
- E4 — an untracked in-repository path at final `HEAD`: `tracked-tree-clean`
  fails and archiver step 17 fails.
- E5 — a newly archived change with no `archive(<change>):` commit, or one
  unreachable from `HEAD`: the orchestrator fails the change.
- E6 — the archiver's staged-set inspection finds a path outside the explicit
  archive set: fail closed (retained requirement, unchanged).

**Scope and registry cases**

- S1 — the 7 files already tracked at `92a16d5`: unchanged, no-op add, become
  ordinary; no dedicated handling and no exclude rule.
- S2 — the 288 untracked files across 45 dated directories: staged as additions;
  `git ls-files` count must equal the `find` count (295).
- S3 — an empty dated directory: not applicable. None exists, and git cannot
  track an empty directory anyway.
- S4 — a nested `.gitignore`/`.gitattributes` or symlink inside the archive tree
  that would defeat or change the add: not applicable. Verified absent:
  `find openspec/changes/archive -name .gitignore -o -name .gitattributes -o
  -type l` returns nothing.
- S5 — run state stays ignored: `.opsx-run/` and `.opsx-plan/` still excluded
  after the edit.
- S6 — a dated directory whose files are all already tracked: no new paths, no
  failure.
- S7 — non-Markdown content in the archive tree: only 44 `.openspec.yaml`
  schema markers; no binaries, no symlinks; largest file 38 KB.
- S8 — non-uniform retained inventory: 46 dated directories, of which all carry
  `proposal.md` and `tasks.md`, 42 carry `design.md`, and 44 carry
  `.openspec.yaml`. The back-fill tracks what exists and invents nothing, so the
  guarantee is scoped to the tree on disk, not to an artifact type.
- S9 — the 31 directories / 152 files deleted by `f44cb3a`: absent from `HEAD`,
  present at `f44cb3a^`. Not back-filled, not deleted, not rewritten; out of
  scope by G2. Their absence from `HEAD` does not weaken the guarantee, which is
  about the tree retained on disk at back-fill time.

**Cache invariants** — not applicable. This change introduces no cache key,
collision, invalidation, single-flight, or stale-while-revalidate surface. The
step-11 ignore probe is a per-dispatch git query, not a cache, and must not be
memoized across a run because the answer decides the staging branch.

**Parity checks**

- P1 — archiver step 11's probe, `groundtruth.archive_dir_ignored`, and
  `orchestrator/opsx-plan.py`'s two evidence gates must all read the same
  answer (tracked) from the same `--no-index` question.
- P2 — `orchestrator/README.md` prose must match the actual ignore state.
- P3 — the delta's `MODIFIED` headers must match the canonical spec's existing
  requirement titles, and its `REMOVED` titles must exist there.
- P4 — `codex-cli-adapter:131,141` must agree with the archiver's staged set;
  already true, no delta (D7).
- P5 — every command the artifacts rely on must print what the artifact claims it
  prints. `git ls-tree --name-only HEAD -- openspec/changes/archive` prints only
  the tree entry `openspec/changes/archive`; the enumerating form is
  `git ls-tree --name-only HEAD:openspec/changes/archive/` (verified: it prints a
  child directory name). The delta scenario and task 1.6 use the enumerating
  form.

**Guards**

- G1 — no history rewrite: additive commit only; no amend, rebase, filter, or
  force-push.
- G2 — no restoration of the 31 `f44cb3a` archives. They stay available at
  `f44cb3a^` and are neither added to `HEAD` nor removed from history.
- G3 — no runtime behavior change: `lib/orchestrator/` and `orchestrator/` are
  untouched, proved by the diff's pathspec. The only phase-agent change is the
  canonical archiver body's staging action, which is regenerated into every
  adapter rather than hand-edited, proved by
  `scripts/generate-phase-agents.py --check` exiting `0` and by the diff's
  pathspec listing only `core/phase-agents/archiver.md` plus its renders.
- G4 — local-only delivery: no push, no branch, no pull request.
- G5 — the implementation plan is not edited.
- G6 — the policy regression guard (D10) is the only automated detector of a
  re-added ignore rule or an incomplete back-fill. It lives in `tests/` as a
  stdlib unittest, not in the runtime, because the runtime branches on the ignore
  state instead of rejecting it.

## Baseline test modifications

Expected: **none**. No baseline test created by an archived change asserts this
repository's ignore state; `tests/orchestrator/test_groundtruth.py:192` and
`:197` construct their own repository and ignore rule. One test file is **added**
(`tests/test_archive_tracking_policy.py`, D10); adding is not modifying, and no
existing assertion is touched. If implementation finds a test that fails only
because of this change, it is amended and reported here with the archived change
that created it, its original assertion, and the new one. Silently rewriting a
baseline test is a finding, not a fix.

## Open Questions

- The plan's `## Capability Ownership` row for `archive-commit-hygiene` names
  **change 7** as the sole amend owner. This standalone change now amends the
  same capability. Who owns the final merge of that capability's delta — this
  change landing first and change 7 amending on top, or the orchestrator
  re-pointing the plan row — is an orchestrator decision. It does not change
  these artifacts: both orders produce the same end state, because change 7's
  edits (retiring deterministic-delivery clauses and the adapter-consistency
  list) target requirements this change leaves untouched.
