# Proposal: condense-plan-handoff-gate-specs-second

## Why

OpenSpec CLI 2.3.0 fails a requirement body longer than 500 characters under
`--strict`, and `openspec validate --all --strict` — the gate `AGENTS.md`
mandates — is red on the pre-existing corpus for that reason. Batches 1–9 of this
plan archived on 2026-12-10 and left **27** requirement-length findings across **3**
capabilities plus **1** placeholder-`Purpose` finding, `26 passed` and `3 failed`
out of 29 items.

`plan-handoff-gate` carries **8** of the 27, and it is the only capability this plan
splits across two changes, because its 18 findings exceed the one-change budget of
at most 10 rewritten requirements (plan, *Capability Ownership*). The eight
remaining findings are at `requirements[10]`, `[11]`, `[12]`, `[13]`, `[14]`,
`[15]`, `[17]` and `[19]` of its 53 requirements; the capability has no placeholder
`Purpose`. `condense-plan-handoff-gate-specs-first` (batch 9, archived at this HEAD)
owns indices 0–9; this change owns **the remaining eight and nothing else**, and
completes the capability.

This capability is the transition contract of a plan-level run. Its eight remaining
long bodies state the review-convergence loop, the finding taxonomy, the
carry-forward rule, the human-gate resolution and enforcement, the bounded ledger,
the operator-statement limits, the liveness rule, and the controller floor. Each
states sound obligations; only the shape is unreadable to 2.3.0.

This change is batch 10 of the twelve that restore a green strict corpus without
weakening an obligation. With it, every one of the capability's original 18
findings is cleared.

## What Changes

- **Batch 10 of 12.** This change rewrites the eight over-length requirements of
  `plan-handoff-gate` that batch 9 left: indices 10, 11, 12, 13, 14, 15, 17 and 19.
- **Remedy.** Each requirement is condensed first, then split at a behaviour
  boundary where condensation alone cannot reach the limit. The MODIFIED
  requirement keeps its original name, its first behaviour, and **all** of its
  existing scenarios (28 in total, byte-identical); each behaviour moved out becomes
  an ADDED requirement stating one behaviour with one new scenario (19 new). No
  requirement is renamed, deleted, or merged, and no obligation is dropped. The
  delta set is 8 MODIFIED + 19 ADDED = 27 deltas.
- **Why the bodies split at all.** The eight live bodies measure 8,065 characters
  under the validator's own extraction (1.20× to 3.08× the limit). Their excess is
  enumerated content — the three finding classes and their precedence, the eight
  carry-forward record fields, the gate-resolution ladder and its fail-closed
  exits, the six ledger fields and the packet inventory,
  the three operator-statement prohibitions, the interruption conditions, and the
  seven things a plan may not loosen — not duplicated rationale. Index 19 (602) is
  the smallest gap; even there the two behaviours measure 605 together.
- **The centre of gravity.** *Human gates are resolved and enforced* (1,575) keeps
  its name and the resolution ladder at 378 characters and yields four ADDED
  requirements: slug validation against the run's owned slugs, the fail-closed
  unmatched-slug preflight, the gated change and its dependents, and the no-bypass
  floor. *Review convergence is fix while narrowing* (1,539) keeps the fix-round
  definition and the comparison at 405 characters and yields five.
- **The joint confirmation the plan requires.** The plan's Scope for this node adds
  "the confirmation that the first ten deltas and these eight together account for
  every clause in the original eighteen". `design.md` carries it as an
  eighteen-row table: one row per original requirement, naming the owning change,
  that change's delta count, its coverage-table clause and scenario counts, and its
  original and delta character totals. The two changes together carry 70 deltas
  (18 MODIFIED + 52 ADDED), 234 inventoried clauses (122 + 112), and all 66 scenarios of the
  original eighteen.
- **Eight requirements are not touched.** Indices 0–9 belong to the archived
  first change; indices 16 (*Usage accounting is optional*, 203) and 18 (*Handoff
  evidence is proportional*, 498) carry no finding and are rewritten by neither
  change; indices 20–52 are the requirements batch 9 split out.
- **No direct `openspec/specs/` edit.** This capability has no placeholder
  `## Purpose`, so this batch writes no file under `openspec/specs/`.
- **Evidence discipline.** Every rewrite is proved by: a per-requirement length
  check under the validator's own body extraction; a scenario-preservation check
  the CLI also enforces as an ERROR for MODIFIED blocks; a modal audit accounting
  for every difference from the live profile; and eight obligation coverage tables
  mapping every original clause to the delta locus that now carries it, including
  the handoff-record field inventory and the gate-obligation inventory the plan's
  Scope names.
- **Nothing operational moves.** The orchestrator, the archiver, the auditor, the
  hygiene writer, the reviewer, and the handoff contract are described, not
  changed.

## Capabilities

### New Capabilities

None. Every delta in this change restates an existing requirement of an existing
capability.

### Modified Capabilities

**`plan-handoff-gate`** — eight requirements rewritten, 27 deltas:

| Requirement | Index | Live | Disposition | Deltas |
|---|---|---|---|---|
| `Review convergence is fix while narrowing` | 10 | 1539 | split, 5 behaviours out | 6 |
| `Findings are classified before another fix` | 11 | 1231 | split, 3 behaviours out | 4 |
| `Post-archive findings are carried forward, not reopened` | 12 | 668 | split, 1 behaviour out | 2 |
| `Human gates are resolved and enforced` | 13 | 1575 | split, 4 behaviours out | 5 |
| `Bookkeeping is bounded and six fields per row` | 14 | 992 | split, 2 behaviours out | 3 |
| `Operator statements are quoted once` | 15 | 623 | split, 1 behaviour out | 2 |
| `A liveness check does not interrupt a live child` | 17 | 835 | split, 2 behaviours out | 3 |
| `Controller specs set the floor and a plan may only tighten them` | 19 | 602 | split, 1 behaviour out | 2 |

The per-index delta counts sum to 27: 6 + 4 + 2 + 5 + 3 + 2 + 3 + 2.

No requirement is condensed in place in this batch: every one of the eight still
exceeds 500 characters after condensing, because its excess is an enumeration the
plan's rule 3 protects.

## Impact

- **Specs (at archive):** one file under `openspec/specs/` —
  `plan-handoff-gate/spec.md`. No other capability is touched.
- **Requirement inventory:** `plan-handoff-gate` goes from 53 requirements to 72
  (53 − 8 replaced + 8 MODIFIED + 19 ADDED). Nineteen requirement names are added
  and no existing name is removed or renamed. All 28 existing scenarios of the eight
  rewritten requirements survive byte-identically; the 74 scenarios of the 45
  untouched requirements stay live and absent from the delta; 19 new scenarios
  accompany the 19 added requirements, so the capability's scenario count rises from
  102 to 121.
- **Length findings:** this change clears the capability's last **8** findings at
  archive, leaving **0** for `plan-handoff-gate`; the corpus goes from 27 to **19**
  across 2 capabilities (`plan-run-observability` 9, `reviewer-corrective-handoff`
  10) with the placeholder count unchanged at 1.
- **The capability is complete under this plan.** All 18 original findings are
  cleared by `condense-plan-handoff-gate-specs-first` (10) and this change (8); no
  further batch of this series touches `plan-handoff-gate`.
- **Code, tests, docs:** no change. This is specification prose only, so nothing
  outside `openspec/changes/condense-plan-handoff-gate-specs-second/` may change,
  and no file under `openspec/specs/`, `openspec/plans/`, `scripts/`, `core/`,
  `lib/`, `tests/`, `adapters/`, or `install.sh` may change.
- **Gates:** this change's own `openspec validate <slug> --strict` must be `0`;
  `python3 -m unittest discover -t . -s tests` must stay green;
  `python3 scripts/generate-phase-agents.py --check` must stay clean.
  `openspec validate --all --strict` still reports 27 length findings corpus-wide
  until this change archives; the series exit gate is zero failures, which two later
  batches still owe and this change does not claim.
