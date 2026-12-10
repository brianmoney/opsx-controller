# Proposal: condense-plan-handoff-gate-specs-first

## Why

OpenSpec CLI 2.3.0 fails a requirement body longer than 500 characters under
`--strict`, and `openspec validate --all --strict` — the gate `AGENTS.md`
mandates — is red on the pre-existing corpus for that reason. Batches 1–8 of this
plan archived on 2026-12-10 and left **37** requirement-length findings across 3
capabilities plus **1** placeholder-`Purpose` finding, `26 passed` and `3 failed`
out of 29 items.

`plan-handoff-gate` carries **18** of the 37 — the largest remaining block — and it
is the only capability this plan splits across two changes, because 18 rewritten
requirements exceed the one-change budget of at most 10 rewritten requirements
(plan, *Capability Ownership*). The 18 findings are at `requirements[0]` through
`[15]`, `[17]` and `[19]` of its twenty requirements; `[16]` (203 characters) and
`[18]` (498) are under the limit. This change owns **the first ten — indices 0
through 9** — and nothing else; `condense-plan-handoff-gate-specs-second` owns
indices 10–15, 17 and 19.

This capability is the transition contract of a plan-level run: what a completed
change must prove before the next one may start, what the archiver's clean-`HEAD`
record contains, what the release auditor checks, how repair and convergence are
scoped, and which decisions are the orchestrator's. Its ten long bodies state
sound obligations; only their shape is unreadable to 2.3.0.

This change is batch 9 of the twelve that restore a green strict corpus without
weakening an obligation.

## What Changes

- **Batch 9 of 12.** This change rewrites the first ten over-length requirements of
  `plan-handoff-gate`: indices 0, 1, 2, 3, 4, 5, 6, 7, 8 and 9.
- **Remedy.** Each requirement is condensed first, then split at a behaviour
  boundary where condensation alone cannot reach the limit. The MODIFIED
  requirement keeps its original name, its first behaviour, and **all** of its
  existing scenarios (38 in total, byte-identical); each behaviour moved out
  becomes an ADDED requirement stating one behaviour with one new scenario (33
  new). No requirement is renamed, deleted, or merged, and no obligation is
  dropped. The delta set is 10 MODIFIED + 33 ADDED = 43 deltas.
- **Why the bodies split at all.** The ten live bodies measure 12,736 characters
  under the validator's own extraction (1.08× to 6.72× the limit) and their excess
  is enumerated content — the six clean-`HEAD` record fields, the eight
  fail-closed conditions, the nine release-audit checks, the nine reproducibility
  checks, the repair phases, and the stop list — not duplicated rationale. Index 0
  (600 → 397) is the only condensation-only rewrite. Indices 5, 7 and 9 condense to
  283, 236 and 327 characters with one, two and one split-off body; indices 1, 2,
  3, 4, 6 and 8 span 887–3,360 characters and cannot be condensed under the limit
  without deleting an obligation.
- **The centre of gravity.** *``poc`` and ``phase`` use the archiver clean-HEAD
  record* (3,360, the longest body this change rewrites) keeps its name and its dispatch form at 257 characters and yields seven
  ADDED requirements: the implementation set and its per-path proof, the
  fail-closed conditions on that proof, the `PLAN_PATH`/`ACCEPTED_PLAN` dispatch
  inputs, the plan proof itself, the orchestrator's verification of returned proof,
  ancestor-committed source, the frozen-candidate snapshot identity, and the
  record's single verified `HEAD`. Its 31 clauses each have a locus.
- ***The handoff verifies a reproducible HEAD* (1,797) splits along its own nine
  numbered checks** — the same nine names *``release`` uses a fresh independent
  audit* lists — so each ADDED requirement owns exactly one named check.
- **Ten requirements are not touched.** Indices 10–15, 17 and 19 stay over-length
  for the companion change, and indices 16 (203) and 18 (498) are already under
  the limit. This change does not attempt to make the capability validate
  strictly.
- **No direct `openspec/specs/` edit.** This capability has no placeholder
  `## Purpose`, so this batch writes no file under `openspec/specs/`.
- **Evidence discipline.** Every rewrite is proved by: a per-requirement length
  check under the validator's own body extraction; a scenario-preservation check
  the CLI also enforces as an ERROR for MODIFIED blocks; a modal audit accounting
  for every difference from the live modal profile; and ten obligation inventories
  in `design.md` mapping every original clause to the delta locus that now carries
  it, including the handoff-record field inventory and the gate-obligation
  inventory the plan's Scope names.
- **Nothing operational moves.** The orchestrator, the archiver, the auditor, the
  hygiene writer, and the handoff contract are described, not changed.

## Capabilities

### New Capabilities

None. Every delta in this change restates an existing requirement of an existing
capability.

### Modified Capabilities

**`plan-handoff-gate`** — ten requirements rewritten, 43 deltas:

| Requirement | Index | Live | Disposition | Deltas |
|---|---|---|---|---|
| `A change is not complete until the handoff is verified` | 0 | 600 | condensed, 2 tier clauses relocated to 2 and 3 | 1 |
| `The contract covers the approved model-level standalone route` | 1 | 1144 | split, 2 behaviours out | 3 |
| `` `poc` and `phase` use the archiver clean-HEAD record `` | 2 | 3360 | split, 7 behaviours out | 8 |
| `` `release` uses a fresh independent audit `` | 3 | 2108 | split, 6 behaviours out | 7 |
| `The handoff verifies a reproducible HEAD` | 4 | 1797 | split, 8 checks out | 9 |
| `Evidence manifests are read from HEAD` | 5 | 588 | split, 1 behaviour out | 2 |
| `Handoff repair is scoped and re-audited at release` | 6 | 1065 | split, 3 behaviours out | 4 |
| `Archive-only completion blocks the next change` | 7 | 651 | split, 2 behaviours out | 3 |
| `Orchestrator-owned changes continue autonomously` | 8 | 887 | split, 2 behaviours out | 3 |
| `Commits and amendments are local to the run` | 9 | 536 | split, 1 behaviour out | 2 |

The eight requirements left to `condense-plan-handoff-gate-specs-second` carry the
remaining findings and are not in this delta: *Review convergence is fix while
narrowing* (index 10), *Findings are classified before another fix* (11),
*Post-archive findings are carried forward, not reopened* (12), *Human gates are
resolved and enforced* (13), *Bookkeeping is bounded and six fields per row* (14),
*Operator statements are quoted once* (15), *A liveness check does not interrupt a
live child* (17) and *Controller specs set the floor and a plan may only tighten
them* (19). Indices 16 (*Usage accounting is optional*, 203) and 18 (*Handoff
evidence is proportional*, 498) carry no finding and are not rewritten by either
change.

## Impact

- **Specs (at archive):** one file under `openspec/specs/` —
  `plan-handoff-gate/spec.md`. No other capability is touched.
- **Requirement inventory:** `plan-handoff-gate` goes from 20 requirements to 53
  (20 − 10 replaced + 10 MODIFIED + 33 ADDED). Thirty-three requirement names are
  added and no existing name is removed or renamed. All 38 existing scenarios of
  the ten rewritten requirements survive byte-identically; the 31 scenarios of the
  eight companion-owned requirements and of the two under-limit requirements stay
  live and absent from the delta; 33 new scenarios accompany the 33 added
  requirements. The capability's requirement count rises by 33 and the corpus
  requirement count rises by the same 33.
- **Length findings:** this change clears 10 of the capability's 18 findings at
  archive, leaving **8** (`requirements[10]`, `[11]`, `[12]`, `[13]`, `[14]`,
  `[15]`, `[17]`, `[19]`), and the corpus goes from 37 to **27** across 2 + 1
  capabilities with the placeholder count unchanged at 1.
- **Code, tests, docs:** no change. This is specification prose only, so nothing
  outside `openspec/changes/condense-plan-handoff-gate-specs-first/` may change,
  and no file under `openspec/specs/`, `openspec/plans/`, `scripts/`, `core/`,
  `lib/`, `tests/`, `adapters/`, or `install.sh` may change.
- **Gates:** this change's own `openspec validate <slug> --strict` must be `0`;
  `python3 -m unittest discover -t . -s tests` must stay green;
  `python3 scripts/generate-phase-agents.py --check` must stay clean.
  `openspec validate --all --strict` still reports 37 length findings corpus-wide
  until this change archives, and stays red until the last batch lands; that is the
  series exit gate, not this change's gate, and this change does not claim it.
