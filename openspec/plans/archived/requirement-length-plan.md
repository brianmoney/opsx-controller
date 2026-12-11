---
title: Requirement-Length Corpus Repair
doc_type: implementation-plan
status: completed
acceptance: phase
updated: 2026-12-11
---

> **COMPLETED — do not resume.** All twelve `condense-*` changes were
> implemented and archived 2026-12-10/11; `openspec validate --all --strict`
> passes with 29 passed, 0 failed under openspec 2.3.0. This closes finding F1
> from the agent-first overhaul acceptance record.

# Requirement-Length Corpus Repair

## Purpose

`openspec` 2.3.0 made requirement length a strict-mode failure: a requirement
body over 500 characters now raises `Requirement text is very long (>500
characters)`, and `--strict` reports the spec invalid. The threshold is a hard
constant in the CLI with no project-config override, and the repository's
mandated gate is `openspec validate --all --strict`, so the corpus itself has to
shrink. The baseline at authoring time is `Totals: 8 passed, 22 failed (30
items)`: 98 requirement-length findings across 22 capabilities plus 5
placeholder-`## Purpose` findings, with `openspec/specs/` unmodified since
`f9424a9`.

This plan converts that red gate green in twelve cohesive changes. Each change
rewrites one capability or a small group of capabilities: condense first, split
only at a behaviour boundary, keep every existing scenario, and prove
clause-by-clause that no normative obligation was lost. No behaviour changes and
no adversarial capability is renamed; the corpus keeps its meaning and loses its
wordiness.

Finding origin: F1 in
`openspec/changes/archive/2026-12-10-reconcile-agent-first-documentation-and-verify-execution/acceptance.md`.

### Series Coordination

The operator ruled on 2026-12-10 that this series supersedes
`adopt-openspec-2-compatibility` tasks 5.1–5.22 in full across all 22
capabilities. That change declares 22 modified capabilities and would author its
own delta set at apply time; two independent rewrites of the same 98
requirements would leave no authoritative wording, and the apply-time-authored
set carries no obligation audit. That change keeps its CLI-compatibility work
and must drop those tasks and shrink its capability list; its task 4.1 (the same
five placeholder Purposes this series owns) is its owner's open item. This plan
cannot edit that change.

Ordering constraint: this series' changes archive **before**
`adopt-openspec-2-compatibility`. A sibling-first landing would place
differently-worded bodies in these capabilities, and each batch's deltas —
written against `f9424a9` text — would then silently overwrite them.

### Rewrite Discipline

Every change in this plan obeys the same four rules, inherited from the authored
batch 1:

1. **Condense before splitting.** Delete restatement, duplicated rationale, and
   words carrying no obligation. Move an instance list into a scenario only when
   that scenario already carries it, so the edit deletes duplication rather than
   demoting an obligation.
2. **Split only at a behaviour boundary.** A requirement that still exceeds 500
   characters after condensing because it states two or more independent
   behaviours keeps its name, its first behaviour, and **all** existing
   scenarios; each extra behaviour becomes an ADDED requirement with one new
   scenario. A compound obligation ("X only when C") is never fragmented.
3. **No obligation lost.** A rewrite may not drop a normative clause, an
   enumerated obligation, a scope qualifier, or a named evidence field. Each
   change carries a coverage table that maps every original clause to its delta
   locus, and states explicitly where a clause was relocated into a scenario or
   a sibling delta.
4. **No new obligation, no direction change.** A rewrite does not introduce a
   `SHALL` that did not exist, and does not flip a polarity. The one permitted
   exception is an indicative-to-`SHALL` conversion forced by strict validation
   in a split-off ADDED requirement, which the change must record with its
   justification.

## Capability Ownership

No new capability is introduced. Every capability this plan touches already
exists under `openspec/specs/`, and each has exactly one owning change.

| Capability | Length findings | Placeholder Purpose | Owning change |
|---|---|---|---|
| `adapter-aware-plan-compilation` | 1 | no | `condense-single-long-requirement-specs` |
| `bounded-compile-prompt-context` | 1 | no | `condense-single-long-requirement-specs` |
| `dsh-adapter` | 1 | no | `condense-single-long-requirement-specs` |
| `durable-plan-supervision` | 1 | no | `condense-single-long-requirement-specs` |
| `orchestrator-module-layout` | 1 | no | `condense-single-long-requirement-specs` |
| `per-change-conclusion-command` | 1 | no | `condense-single-long-requirement-specs` |
| `plan-manifest-lifecycle` | 1 | yes | `condense-single-long-requirement-specs` |
| `plan-operator-cli` | 1 | yes | `condense-single-long-requirement-specs` |
| `adapter-model-configuration` | 6 | no | `condense-adapter-model-configuration-specs` |
| `adaptive-plan-splitting` | 7 | no | `condense-adaptive-plan-splitting-specs` |
| `archive-commit-hygiene` | 8 | no | `condense-archive-commit-hygiene-specs` |
| `claude-code-plan-authoring` | 3 | yes | `condense-authoring-contract-specs` |
| `conductor-delegation-contract` | 3 | no | `condense-authoring-contract-specs` |
| `task-completeness-gates` | 3 | no | `condense-authoring-contract-specs` |
| `codex-cli-adapter` | 2 | no | `condense-adapter-and-installer-specs` |
| `shared-orchestrator-installation` | 4 | no | `condense-adapter-and-installer-specs` |
| `universal-installer` | 2 | no | `condense-adapter-and-installer-specs` |
| `phase-agent-generation` | 6 | yes | `condense-phase-agent-generation-specs` |
| `plan-authoring-guidance` | 9 | no | `condense-plan-authoring-guidance-specs` |
| `plan-handoff-gate` | 18 | no | `condense-plan-handoff-gate-specs-first` then `condense-plan-handoff-gate-specs-second` |
| `plan-run-observability` | 9 | yes | `condense-plan-run-observability-specs` |
| `reviewer-corrective-handoff` | 10 | no | `condense-reviewer-corrective-handoff-specs` |

`plan-handoff-gate` is the only capability split across two changes, because 18
rewritten requirements exceed the one-change budget below. Each change sizes to
**at most 10 rewritten requirements**, which is the largest delta set this
repository has archived in one commit without the CLI's >10-delta advisory
becoming an argument about the batch itself.

## Phase 1: Retired-surface prose

### Change: `condense-single-long-requirement-specs`

**Purpose:** Rewrite the eight over-length requirements in the capabilities whose
behaviour surface is already retired, proving the rewrite procedure on prose
whose obligations are prohibitions rather than live contracts.

**Depends on:** None.

**Capabilities:** `adapter-aware-plan-compilation`,
`bounded-compile-prompt-context`, `dsh-adapter`, `durable-plan-supervision`,
`orchestrator-module-layout`, `per-change-conclusion-command`,
`plan-manifest-lifecycle`, `plan-operator-cli`.

**Scope:** Eight requirements across eight capabilities: three condensed in place
and five split at a behaviour boundary, fifteen deltas in total. `dsh-adapter` is
the batch's live contract — both install modes, `--verify`/`--dry-run`,
marker-based removal, usage failure — and is carried deliberately so the
behaviour-boundary rule is exercised against real installer obligations rather
than only retirement prose. Also replaces the two placeholder `## Purpose`
sections in `plan-manifest-lifecycle` and `plan-operator-cli` by direct main-spec
edit, because the CLI cannot repair a placeholder through a delta.

**Out of scope:** Any other capability; any behaviour change; any requirement
rename; the CLI-version question; any policy change to `--strict`.

**Success parameters:** `openspec validate condense-single-long-requirement-specs
--strict` exits 0. `openspec show
condense-single-long-requirement-specs --json --deltas-only` reports `deltaCount
15`. Every delta body is at most 500 characters under the validator's own
extraction and shorter than the live body it replaces; every one of the 22
existing scenarios in these eight capabilities is present byte-identically after
archive; each requirement keeps `SHALL`/`MUST` and at least one scenario. After
archive, `openspec validate --all --strict` reports zero requirement-length and
zero placeholder-`Purpose` findings for all eight capabilities, and 90
requirement-length findings remain in the other 14 capabilities.
`python3 -m unittest discover -t . -s tests` exits 0.
`python3 scripts/generate-phase-agents.py --check` exits 0. `git diff --stat
f9424a9 -- openspec/specs` names only these eight capability files.

## Phase 2: Configuration, splitting, hygiene, and authoring contracts

### Change: `condense-adapter-model-configuration-specs`

**Purpose:** Rewrite the six over-length requirements of the model-configuration
capability, whose ladder, seeded-file rule, and fail-closed exits are the
operator's most-read contract.

**Depends on:** None.

**Capabilities:** `adapter-model-configuration`.

**Scope:** Six requirements condensed in place or split at a behaviour boundary,
under the same four rules, with a coverage table mapping each ladder rung, the
two file locations, the seeding rule, the file-outranks-environment precedence,
and both non-zero exit meanings to their delta locus.

**Out of scope:** Changing the ladder, the file locations, the seeding rule, or
either exit code; `lib/models/`; the README section that documents them.

**Success parameters:** `openspec validate
condense-adapter-model-configuration-specs --strict` exits 0; every delta body is
at most 500 characters and shorter than the live body; all existing scenarios are
preserved byte-identically; the coverage table accounts for every ladder rung and
both exit meanings. After archive, `openspec validate --all --strict` reports
zero requirement-length findings for `adapter-model-configuration`.
`python3 -m unittest discover -t . -s tests` exits 0.

### Change: `condense-adaptive-plan-splitting-specs`

**Purpose:** Rewrite the seven over-length requirements of the splitting
capability so the split-authority and child-dependency contract survives at
requirement length.

**Depends on:** None.

**Capabilities:** `adaptive-plan-splitting`.

**Scope:** Seven requirements condensed or split, with the coverage table
mapping the exact-authorization rule, the child-dependency rule, the obligation
map, the aggregate-exit rule, and the no-implicit-authority rule to their delta
loci.

**Out of scope:** Changing split authority semantics, `split_authorizations`
syntax, or the controller's split floor.

**Success parameters:** `openspec validate condense-adaptive-plan-splitting-specs
--strict` exits 0; every delta body is at most 500 characters and shorter than
the live body; all scenarios preserved byte-identically; the coverage table
accounts for every authority and dependency clause. After archive, `openspec
validate --all --strict` reports zero requirement-length findings for
`adaptive-plan-splitting`. `python3 -m unittest discover -t . -s tests` exits 0.

### Change: `condense-archive-commit-hygiene-specs`

**Purpose:** Rewrite the eight over-length requirements of archive-commit
hygiene, the capability that decides what a compliant archive commit contains.

**Depends on:** None.

**Capabilities:** `archive-commit-hygiene`.

**Scope:** Eight requirements condensed or split, with the coverage table mapping
the tracked-archive rule, the dated-directory rule, the per-path content-proof
rule, the clean-`HEAD` record, and the no-`git add -A` rule to their delta loci.

**Out of scope:** Changing what an archive commit must contain, or any archiver
behaviour.

**Success parameters:** `openspec validate condense-archive-commit-hygiene-specs
--strict` exits 0; every delta body is at most 500 characters and shorter than
the live body; all scenarios preserved byte-identically; every required archive
record field is accounted for. After archive, `openspec validate --all --strict`
reports zero requirement-length findings for `archive-commit-hygiene`.
`python3 -m unittest discover -t . -s tests` exits 0.

### Change: `condense-authoring-contract-specs`

**Purpose:** Rewrite nine over-length requirements across the three
authoring-contract capabilities and replace the placeholder Purpose in the
Claude Code authoring capability.

**Depends on:** None.

**Capabilities:** `claude-code-plan-authoring` (3 findings, 1 placeholder
Purpose), `conductor-delegation-contract` (3), `task-completeness-gates` (3).

**Scope:** Nine requirements condensed or split, plus one direct main-spec
`## Purpose` replacement. The coverage tables map each delegation obligation, each
gate rule, and each authoring-surface statement to its delta locus.

**Out of scope:** Changing delegation semantics, gate evaluation, or any adapter's
installed surfaces.

**Success parameters:** `openspec validate condense-authoring-contract-specs
--strict` exits 0; every delta body is at most 500 characters and shorter than
the live body; all scenarios preserved byte-identically. After archive, `openspec
validate --all --strict` reports zero requirement-length and zero
placeholder-`Purpose` findings for all three capabilities. `python3 -m unittest
discover -t . -s tests` exits 0.

## Phase 3: Adapter, installer, and generation surfaces

### Change: `condense-adapter-and-installer-specs`

**Purpose:** Rewrite eight over-length requirements across the two unsupported
adapters and the shared installer, whose cleanup and retention rules are
operator-visible.

**Depends on:** None.

**Capabilities:** `codex-cli-adapter` (2), `shared-orchestrator-installation`
(4), `universal-installer` (2).

**Scope:** Eight requirements condensed or split, with the coverage tables
mapping the authoring-only boundary, the retained inventory, the two attribution
tiers, the `--verify` contract, and the inherited exact-path exception to their
delta loci.

**Out of scope:** Changing installed surfaces, attribution tiers, or any
installer script.

**Success parameters:** `openspec validate condense-adapter-and-installer-specs
--strict` exits 0; every delta body is at most 500 characters and shorter than
the live body; all scenarios preserved byte-identically; every retained path and
diagnostic string in the live text is accounted for. After archive, `openspec
validate --all --strict` reports zero requirement-length findings for all three
capabilities. `python3 -m unittest discover -t . -s tests` exits 0 and
`python3 scripts/generate-phase-agents.py --check` exits 0.

### Change: `condense-phase-agent-generation-specs`

**Purpose:** Rewrite the six over-length requirements of phase-agent generation
and replace its placeholder Purpose.

**Depends on:** None.

**Capabilities:** `phase-agent-generation` (6 findings, 1 placeholder Purpose).

**Scope:** Six requirements condensed or split, plus one direct main-spec
`## Purpose` replacement. The coverage table maps the eight-role rule, the
canonical-body/template/output split, the generator rule, and the drift-check
rule to their delta loci.

**Out of scope:** Changing the generator, the canonical bodies, the templates, or
the committed outputs.

**Success parameters:** `openspec validate
condense-phase-agent-generation-specs --strict` exits 0; every delta body is at
most 500 characters and shorter than the live body; all scenarios preserved
byte-identically. After archive, `openspec validate --all --strict` reports zero
requirement-length and zero placeholder-`Purpose` findings for
`phase-agent-generation`, and `python3 scripts/generate-phase-agents.py --check`
exits 0.

## Phase 4: Authoring guidance and the handoff gate

### Change: `condense-plan-authoring-guidance-specs`

**Purpose:** Rewrite the nine over-length requirements of the authoring-guidance
capability, the reference every plan author reads.

**Depends on:** None.

**Capabilities:** `plan-authoring-guidance` (9).

**Scope:** Nine requirements condensed or split — including the longest body in
the corpus at 4547 characters, which needs several splits at behaviour
boundaries. The coverage table maps each structural rule, each section
requirement, and each validator behaviour to its delta locus.

**Out of scope:** Changing the authoring rules, the validator, or
`core/plan-authoring.md`.

**Success parameters:** `openspec validate condense-plan-authoring-guidance-specs
--strict` exits 0; every delta body is at most 500 characters and shorter than
the live body; all existing scenarios preserved byte-identically; every
structural rule in the 4547-character body is placed in a delta and accounted for
in the coverage table. After archive, `openspec validate --all --strict` reports
zero requirement-length findings for `plan-authoring-guidance`. `python3 -m
unittest discover -t . -s tests` exits 0.

### Change: `condense-plan-handoff-gate-specs-first`

**Purpose:** Rewrite the first ten of `plan-handoff-gate`'s eighteen over-length
requirements, halving the corpus' largest remaining warning block.

**Depends on:** None.

**Capabilities:** `plan-handoff-gate` (10 of 18 findings).

**Scope:** The first ten requirements of the capability under the four rewrite
rules, with a coverage table mapping each handoff-record field and each gate
obligation to its delta locus. This change does not attempt to make the
capability validate strictly; eight findings remain for the second change.

**Out of scope:** The remaining eight requirements; changing the handoff contract;
any handoff-record field.

**Success parameters:** `openspec validate
condense-plan-handoff-gate-specs-first --strict` exits 0; every delta body is at
most 500 characters and shorter than the live body; all existing scenarios of the
ten rewritten requirements preserved byte-identically. After archive, `openspec
validate --all --strict` reports **8** remaining requirement-length findings for
`plan-handoff-gate`, down from 18. `python3 -m unittest discover -t . -s tests`
exits 0.

### Change: `condense-plan-handoff-gate-specs-second`

**Purpose:** Rewrite the remaining eight over-length requirements of
`plan-handoff-gate` so the capability validates strictly.

**Depends on:** `condense-plan-handoff-gate-specs-first`.

**Capabilities:** `plan-handoff-gate` (remaining 8 findings).

**Scope:** The final eight requirements, with the same coverage discipline, plus
the confirmation that the first ten deltas and these eight together account for
every clause in the original eighteen.

**Out of scope:** The ten requirements owned by the first change; any handoff
contract change.

**Success parameters:** `openspec validate
condense-plan-handoff-gate-specs-second --strict` exits 0; every delta body is at
most 500 characters and shorter than the live body; all existing scenarios
preserved byte-identically. After archive, `openspec validate --all --strict`
reports zero requirement-length findings for `plan-handoff-gate`. `python3 -m
unittest discover -t . -s tests` exits 0.

## Phase 5: Observability and review contracts

### Change: `condense-plan-run-observability-specs`

**Purpose:** Rewrite the nine over-length requirements of plan-run observability
and replace its placeholder Purpose.

**Depends on:** None.

**Capabilities:** `plan-run-observability` (9 findings, 1 placeholder Purpose).

**Scope:** Nine requirements condensed or split, plus one direct main-spec
`## Purpose` replacement. The coverage table maps the telemetry-input rule, the
read-only aggregator rule, every leaderboard entry field, and each reporting
obligation to its delta locus.

**Out of scope:** Changing the aggregator, the telemetry contract, or any
leaderboard field.

**Success parameters:** `openspec validate
condense-plan-run-observability-specs --strict` exits 0; every delta body is at
most 500 characters and shorter than the live body; all scenarios preserved
byte-identically; every leaderboard field and rate is accounted for. After
archive, `openspec validate --all --strict` reports zero requirement-length and
zero placeholder-`Purpose` findings for `plan-run-observability`. `python3 -m
unittest discover -t . -s tests` exits 0.

### Change: `condense-reviewer-corrective-handoff-specs`

**Purpose:** Rewrite the ten over-length requirements of the reviewer
corrective-handoff capability, the last warning block in the corpus.

**Depends on:** None.

**Capabilities:** `reviewer-corrective-handoff` (10).

**Scope:** Ten requirements condensed or split, with the coverage table mapping
each finding-classification rule, each closure-evidence obligation, and each
round-budget rule to its delta locus.

**Out of scope:** Changing review semantics, finding classification, or the
convergence policy.

**Success parameters:** `openspec validate
condense-reviewer-corrective-handoff-specs --strict` exits 0; every delta body is
at most 500 characters and shorter than the live body; all scenarios preserved
byte-identically. After archive, `openspec validate --all --strict` reports zero
requirement-length findings for `reviewer-corrective-handoff`, and the corpus
gate reaches zero failures. `python3 -m unittest discover -t . -s tests` exits 0.

## Recommended Sequence

Run the phases in order; within a phase any order is safe, because no two
changes touch the same capability and no change's success parameter depends on
another's (the single exception is the handoff pair, which is ordered by an
explicit dependency).

Phase 1 comes first for two reasons: it is already authored, and its eight
capabilities are mostly prohibition text, so it proves the rewrite procedure on
the lowest-risk prose before the series touches live operator contracts. Phase 2
follows because model configuration and archive hygiene are the contracts an
operator reads most; a reviewer's attention is highest there. Phase 3 exercises
the procedure against installer text. Phase 4 takes the two hardest bodies
(authoring guidance and the eighteen-requirement handoff gate) once the procedure
has been proven four times. Phase 5 closes the corpus.

After each archive, re-run `openspec validate --all --strict` and record the
finding count so the series' progress is legible: the baseline is 98 length
findings and 5 placeholder Purposes, and every change must name its expected
after-count in its own success parameters.

## Overall Completion Criteria

- `openspec validate --all --strict` exits 0 with zero failures, zero
  requirement-length findings, and zero placeholder-`Purpose` findings.
- Each of the 22 capabilities named in Capability Ownership has had its findings
  cleared by exactly one change (two for `plan-handoff-gate`), and no other
  capability's text changed.
- Every change in the series archived with its coverage table, its scenario
  preservation proof, and its obligation audit on record.
- `python3 -m unittest discover -t . -s tests` and `python3
  scripts/generate-phase-agents.py --check` pass at every archive boundary.
- No requirement's normative force changed except recorded
  indicative-to-`SHALL` conversions forced by strict validation in split-off
  ADDED requirements.
- The `adopt-openspec-2-compatibility` supersession is resolved by its owner:
  tasks 5.1–5.22 dropped and its capability list shrunk, with this series
  landing first.

## Explicit Non-Goals

- Changing any product behaviour, source, test, installer, or agent instruction.
- Relaxing the gate: dropping `--strict`, pinning the CLI below 2.3.0, or adding
  a config that silences the warning. The rule has no config override and the
  repository mandates strict validation.
- Renaming, merging, splitting, or retiring any capability.
- Editing `openspec/changes/archive/`, `openspec/plans/`, or any historical
  document.
- Rewriting a requirement to fix an unrelated defect (the dormant-supervision
  banner contradiction in `durable-plan-supervision`, or the ambiguous
  "stdlib-only modules that import outside the repository" clause in
  `orchestrator-module-layout`). Those are separate changes.
- Fixing the three new requirement names in batch 1 that do not fully cover their
  own bodies; that is a recorded naming-quality follow-up.

## Suggested Manual Gates

- Before Phase 1 archives: confirm with the owning operator that
  `adopt-openspec-2-compatibility` will drop tasks 5.1–5.22, so the two changes
  cannot both rewrite the same capability.
- After Phase 1 archives: read the eight rewritten requirements in
  `openspec/specs/` and confirm the obligation audit's claim that no prohibition
  weakened — batch 1 is the template every later change will follow.
- Before Phase 4 starts: review the authoring-guidance split plan, since the
  4547-character body is the only one whose split boundaries are not obvious.
- After Phase 5 archives: read the final corpus diff once, end to end, as a
  single review of 98 rewritten requirements.
