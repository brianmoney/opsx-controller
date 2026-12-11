# Proposal: condense-reviewer-corrective-handoff-specs

## Why

OpenSpec CLI 2.3.0 fails a requirement body longer than 500 characters under
`--strict`, and `openspec validate --all --strict` — the gate `AGENTS.md` mandates
— is red on the pre-existing corpus for that reason. Batches 1–11 of this plan
archived on 2026-12-10 and left **10** requirement-length findings in **exactly
one** capability, `reviewer-corrective-handoff`, with **0** placeholder-`Purpose`
findings, `28 passed` and `1 failed` out of 29 items.

`reviewer-corrective-handoff` carries all 10 of the corpus' remaining length
findings, and it is the last capability with any. The findings are at
`requirements[0]` through `requirements[9]` of its 10 requirements — every
requirement in the capability — with measured bodies of 3569, 846, 1287, 758,
1537, 1692, 2261, 1474, 1027 and 979 characters.

The threshold is a constant compiled into the CLI; no project setting relaxes it.
The ten bodies state sound obligations — what a failed review's corrective
handoff contains, how a retry implementer executes it, which coverage matrix a
plan-level review derives and how it reports coverage, how the persisted-field
inventory is adjudicated, how post-archive findings are carried forward, what the
first review and every re-review cover, how prior blockers close, what a reviewer
judges, and how coverage separates current-slice failures from adjacent scope —
and only their shape is unreadable to 2.3.0.

This change is batch 12 of the twelve that restore a green strict corpus without
weakening an obligation. It is the change that takes the corpus gate to zero
failures: after it archives, `openspec validate --all --strict` must exit `0`
with zero requirement-length findings and zero placeholder findings.

## What Changes

- **Batch 12 of 12.** This change rewrites all ten over-length requirements of
  `reviewer-corrective-handoff`: indices 0, 1, 2, 3, 4, 5, 6, 7, 8 and 9.
- **Remedy.** Each requirement is condensed first, then split at a behaviour
  boundary, because condensation alone cannot reach the limit: the ten live
  bodies measure 15,430 characters under the validator's own extraction (1.52× to
  7.14× the limit) and their excess is enumerated obligation — the four handoff
  sections and their contents, the six structured finding fields, the five
  matrix case classes, the three coverage results, the six inventory row values,
  the eight carry-forward record fields, the seven artifacts the first review
  reads, the six closure-record fields — not duplicated rationale. The MODIFIED
  requirement keeps its original name, its first behaviour, and **all** of its
  existing scenarios (54 in total, byte-identical); each behaviour moved out
  becomes an ADDED requirement stating one behaviour with one new scenario (55
  new). No requirement is renamed, deleted, or merged, and no obligation is
  dropped. The delta set is 10 MODIFIED + 55 ADDED = 65 deltas.
- **The centre of gravity.** *Failed reviews produce a self-contained corrective
  handoff* (3,569) keeps the handoff's existence, its four labeled sections, and
  the empty-only-on-pass rule at 313 characters, and yields thirteen ADDED
  requirements: the section duties, the failing-case proof, the reviewer's own
  inspection, deferral disclosure and its non-waiver, classification and its
  precedence, handoff admission, out-of-scope routing, the structured array and
  its stable identity, locus grammar, array presence, and the prose handoff's
  precedence over the array. *The first review is full-scope and every re-review
  covers the regression surface* (2,261) keeps the full-scope reading set and
  enumeration duty at 312 characters and yields seven.
- **No capability is renamed and no new capability appears.** Every delta is a
  requirement of the existing `reviewer-corrective-handoff` capability.
- **No `openspec/specs/` edit.** The capability's `## Purpose` is written prose,
  not the archive placeholder, so this change touches no main spec: every rewrite
  is a delta and the archive applies it.
- **Evidence discipline.** Every rewrite is proved by: a per-requirement length
  check under the validator's own body extraction; a scenario-preservation check
  the CLI also enforces as an ERROR for MODIFIED blocks; a modal audit that shows
  `SHALL NOT`, `MUST`, `MUST NOT`, and `MAY` are unchanged at 33, 0, 0 and 2 and
  accounts for the only difference (`SHALL` 89 → 93, four governing-lead
  restatements across the five split matrix-case bodies); and ten obligation
  coverage tables mapping every original clause to the delta locus that now
  carries it, including the plan-named groups of finding-classification rules,
  closure-evidence obligations, and round-budget rules.
- **Nothing operational moves.** Review semantics, finding classification, the
  convergence policy, and every round budget are described, not changed. The plan
  puts all of them out of scope.

## Capabilities

### New Capabilities

None. Every delta in this change restates an existing requirement of an existing
capability.

### Modified Capabilities

**`reviewer-corrective-handoff`** — ten requirements rewritten, 65 deltas:

| Requirement | Index | Live | Disposition | Deltas |
|---|---|---|---|---|
| `Failed reviews produce a self-contained corrective handoff` | 0 | 3569 | split, 13 behaviours out | 14 |
| `Retry implementers execute the reviewer corrective handoff` | 1 | 846 | split, 3 behaviours out | 4 |
| `Plan-level reviews use an adversarial coverage matrix the reviewer derives` | 2 | 1287 | split, 6 behaviours out | 7 |
| `Reviewers report coverage for every required case` | 3 | 758 | split, 3 behaviours out | 4 |
| `The reviewer adjudicates the persisted-field inventory` | 4 | 1537 | split, 6 behaviours out | 7 |
| `Post-archive findings are carry-forward items, not reopened changes` | 5 | 1692 | split, 6 behaviours out | 7 |
| `The first review is full-scope and every re-review covers the regression surface` | 6 | 2261 | split, 7 behaviours out | 8 |
| `Prior blockers close only through a stable identity and structured evidence` | 7 | 1474 | split, 4 behaviours out | 5 |
| `Reviewers judge the slice's accepted success parameters` | 8 | 1027 | split, 4 behaviours out | 5 |
| `The reviewer owns coverage and separates current-slice failures from adjacent scope` | 9 | 979 | split, 3 behaviours out | 4 |

The per-index delta counts sum to 65: 14 + 4 + 7 + 4 + 7 + 7 + 8 + 5 + 5 + 4.

No requirement is condensed in place in this batch: even the smallest live body
(index 3, 758) carries a three-term result domain, a conditional blocking
obligation, and a single-record contract that a 500-character body cannot hold
without deleting one of them (design D3).

## Impact

- **Specs (at archive):** one file under `openspec/specs/` —
  `reviewer-corrective-handoff/spec.md`, whose ten requirement bodies the delta
  replaces. No other capability is touched, and this change edits no `## Purpose`.
- **Requirement inventory:** `reviewer-corrective-handoff` goes from 10
  requirements to 65 (10 − 10 replaced + 10 MODIFIED + 55 ADDED). Fifty-five
  requirement names are added and no existing name is removed or renamed. All 54
  existing scenarios survive byte-identically; 55 new scenarios accompany the 55
  added requirements, so the capability's scenario count rises from 54 to 109.
- **Length findings:** this change clears the capability's **10** findings at
  archive, leaving **0**. With batches 1–11 having cleared the other 21
  capabilities, the corpus reaches **0** requirement-length findings and **0**
  placeholder findings across 22 capabilities, and `openspec validate --all
  --strict` reaches its zero-failure exit — the plan's Overall Completion
  Criteria, proved by this change's post-archive task rather than predicted here.
- **Code, installer, tests, docs:** no change. This is specification prose, so
  nothing outside `openspec/changes/condense-reviewer-corrective-handoff-specs/`
  may change.
- **Gates:** this change's own `openspec validate <slug> --strict` must be `0`,
  `python3 -m unittest discover -t . -s tests` must stay green, and
  `python3 scripts/generate-phase-agents.py --check` must stay clean. Before
  archive, `openspec validate --all --strict` still reports the 10 live findings
  (this change's delta cannot clear them until it merges) and the capability still
  exits `1`; the zero-failure corpus is the post-archive gate.
