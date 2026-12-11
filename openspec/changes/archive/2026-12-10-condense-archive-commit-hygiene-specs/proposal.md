# Proposal: condense-archive-commit-hygiene-specs

## Why

OpenSpec CLI 2.3.0 fails a requirement body longer than 500 characters under
`--strict`, and `openspec validate --all --strict` — the gate `AGENTS.md` mandates —
is red on the pre-existing corpus for that reason. Batches 1, 2 and 3 of this plan
archived on 2026-12-10 and left **77** requirement-length findings across 12
capabilities plus 3 placeholder-`Purpose` findings.

`archive-commit-hygiene` carries **8** of the 77, at `requirements[0]`, `[1]`, `[2]`,
`[5]`, `[6]`, `[7]`, `[8]` and `[9]`, with bodies of 519 to 1383 characters. Its other
two requirements — index 3, *Plan-level archive runs require an implementation scope*
(445), and index 4, *The archiver fails closed on an archive-only scope with pending
source* (393) — are already under the limit and are not rewritten.

The threshold is a constant compiled into the CLI; no project setting relaxes it.
Those eight bodies state sound obligations — what an archive commit contains, when the
dated archive directory and the change-directory deletion are staged, what evidence
makes an archive durable, and what a tracked archive tree guarantees — and only their
shape is unreadable to 2.3.0.

This change is batch 4 of the twelve that restore a green strict corpus without
weakening an obligation.

## What Changes

- **Batch 4 of 12.** This change rewrites the eight over-length requirements of
  `archive-commit-hygiene`, the capability that decides what a compliant archive commit
  contains.
- **Remedy.** Each requirement is condensed first, then split at a behaviour boundary
  where condensation alone cannot reach the limit: the MODIFIED requirement keeps its
  original name, its first behaviour, and **all** of its existing scenarios (18 in
  total, byte-identical); each behaviour moved out becomes an ADDED requirement stating
  one behaviour with one new scenario (12 new). No requirement is renamed, deleted, or
  merged, and no obligation is dropped. The delta set is 8 MODIFIED + 12 ADDED = 20
  deltas.
- **Two requirements are untouched.** *Plan-level archive runs require an
  implementation scope* and *The archiver fails closed on an archive-only scope with
  pending source* are under the limit and keep their live text and their 4 scenarios
  unchanged.
- **Evidence discipline.** Every rewrite is proved by: a per-requirement length check
  under the validator's own body extraction; a scenario-preservation check the CLI also
  enforces as an ERROR for MODIFIED blocks; a modal audit that shows the delta carries
  the same 36 modal clauses as the live text it replaces; and an obligation inventory
  in `design.md` that maps every original clause — every path, every enumerated member,
  every `SHALL NOT`, and every named archive-record detail — to the paragraph or
  scenario that now carries it.
- **Nothing operational moves.** What an archive commit must contain, and every archiver
  behaviour, are out of scope and unchanged. No modal conversion is made: every live
  clause was already modal, so strict validation forced none.

## Capabilities

### New Capabilities

None. Every delta in this change restates an existing requirement of an existing
capability.

### Modified Capabilities

`archive-commit-hygiene` — eight requirements rewritten, 20 deltas:

| Requirement | Index | Live | Disposition | Deltas |
|---|---|---|---|---|
| `The change directory is inside the explicit archive commit scope` | 0 | 758 | split, 1 behaviour out | 2 |
| `The pre-commit staged-set inspection requires the deletion` | 1 | 583 | split, 1 behaviour out | 2 |
| `Archiver definitions stay consistent across adapters` | 2 | 1089 | split, 2 behaviours out | 3 |
| `An archive-only commit is not completion` | 5 | 519 | condense in place | 1 |
| `The dated archive directory is staged and committed with the archive commit` | 6 | 770 | split, 2 behaviours out | 3 |
| `An archive commit is required evidence of completion` | 7 | 642 | split, 1 behaviour out | 2 |
| `The retained archive tree is tracked and readable from a fresh clone` | 8 | 1383 | split, 3 behaviours out | 4 |
| `The archive commit includes the change-directory deletion and the dated archive destination` | 9 | 898 | split, 2 behaviours out | 3 |

Two requirements carry no length finding and are not touched: index 3 (445) and
index 4 (393).

## Impact

- **Specs (at archive):** one file, `openspec/specs/archive-commit-hygiene/spec.md`. No
  other capability is touched by this change.
- **Requirement inventory:** the capability goes from **10** requirements to **22**
  (10 live − 8 replaced + 8 MODIFIED + 12 ADDED). Twelve requirement names are added
  and no existing name is removed or renamed. All 18 existing scenarios of the eight
  rewritten requirements survive verbatim; 12 new scenarios accompany the 12 added
  requirements. Corpus-wide the requirement count rises by 12, and this capability's
  length findings go from 8 to 0 at archive — the corpus from 77 to 69.
- **Code, installer, tests, docs:** no change. This is specification prose only, and no
  behaviour is altered, so nothing outside `openspec/` may change.
- **Gates:** this change's own `openspec validate <slug> --strict` must be `0`,
  `python3 -m unittest discover -t . -s tests` must stay green, and
  `python3 scripts/generate-phase-agents.py --check` must stay clean.
  `openspec validate --all --strict` still reports 77 length findings corpus-wide until
  this change archives, and stays red until the last batch lands; that is the series
  exit gate, not this change's gate, and this change does not claim it.
- **A note on the subject matter:** this change is itself archived under the capability
  it rewrites, so the rewrite is reviewed against the obligations the archiving run must
  satisfy. Nothing in the rewrite loosens one: every `SHALL NOT` in the eight bodies is
  carried, and the four modal counts are preserved clause for clause (design D8).
