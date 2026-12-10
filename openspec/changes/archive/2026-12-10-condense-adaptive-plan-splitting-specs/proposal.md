# Proposal: condense-adaptive-plan-splitting-specs

## Why

OpenSpec CLI 2.3.0 fails a requirement body longer than 500 characters under
`--strict`, and `openspec validate --all --strict` — the gate `AGENTS.md` mandates —
is red on the pre-existing corpus for that reason alone. Batches 1 and 2 of this plan
archived on 2026-12-10 and left **84** requirement-length findings across 13
capabilities. `adaptive-plan-splitting` carries **7** of them — one at every
`requirements[0]`…`[6]`, that is all seven of its requirements, with bodies of 642 to
2500 characters.

The threshold is a constant compiled into the CLI; no project setting relaxes it.
Those seven bodies state sound obligations — the exact-authorization rule, the
child-dependency rule, the obligation map, the aggregate-exit rule, the
no-implicit-authority rule, and the single authorized writer — and only their shape is
unreadable to 2.3.0.

This change is batch 3 of the twelve that restore a green strict corpus without
weakening an obligation.

## What Changes

- **Batch 3 of 12.** This change rewrites all seven requirements of
  `adaptive-plan-splitting`, the capability that decides when a planned change is the
  wrong unit of work and how a preauthorized, exact child set replaces it.
- **Remedy.** Each requirement is condensed first, then split at a behaviour boundary
  where condensation alone cannot reach the limit: the MODIFIED requirement keeps its
  original name and **all** of its existing scenarios (39 in total, byte-identical), and
  each behaviour moved out becomes an ADDED requirement stating one behaviour with one
  new scenario (18 new). No requirement is renamed, deleted, or merged, and no
  obligation is dropped. The delta set is 7 MODIFIED + 18 ADDED = 25 deltas.
- **One recorded relocation.** The closing sentence of *Changes record an advisory
  sizing observation* — that a split is considered only for orthogonal work or
  independent deploy/rollback units — restates, in different words and with the same
  predicate and both disjuncts, the first sentence of *Splitting is optional and
  orthogonal-only*, which this same change rewrites and keeps. It is deleted under
  rewrite rule 1 (delete duplicated restatement) with the relocation recorded as
  coverage row O5, and its "two unrelated capabilities" gloss is carried by the
  retained scenario *Orthogonal capabilities are separated*.
- **Evidence discipline.** Every rewrite is proved by: a per-requirement length check
  under the validator's own body extraction; a scenario-preservation check the CLI also
  enforces as an ERROR for MODIFIED blocks; and an obligation inventory in `design.md`
  that maps every original clause — every authorization field, every eligibility
  condition, every validator check, every dependency edge, every ledger field, and
  every authority rule — to the paragraph or scenario that now carries it.
- **Nothing operational moves.** Split authority semantics, `split_authorizations`
  syntax, and the controller's split floor are out of scope and unchanged.

## Capabilities

### New Capabilities

None. Every delta in this change restates an existing requirement of an existing
capability.

### Modified Capabilities

`adaptive-plan-splitting` — seven requirements rewritten, 25 deltas:

| Requirement | Disposition | Deltas |
|---|---|---|
| `Changes record an advisory sizing observation` | condense in place | 1 |
| `Split authorizations are exact, model-level named replacements` | split | 7 |
| `Split eligibility preserves tier, gates, human boundary, and history` | split | 2 |
| `The replacement preserves obligations and remaps dependencies` | split | 2 |
| `Materialization freezes the donor and binds a clean revision before child dispatch` | split | 5 |
| `Selection, ledger state, resume, and idempotence fail closed` | split | 3 |
| `Splitting is optional and orthogonal-only` | split | 5 |

The capability has no under-limit requirement: all seven carry a length finding, so all
seven are rewritten and none is left untouched.

## Impact

- **Specs (at archive):** one file,
  `openspec/specs/adaptive-plan-splitting/spec.md`. No other capability is touched by
  this change.
- **Requirement inventory:** the capability goes from **7** requirements to **25**
  (7 − 7 replaced + 7 rewritten + 18 added). Eighteen requirement names are added and
  no existing name is removed or renamed. All 39 existing scenarios survive verbatim;
  18 new scenarios accompany the 18 added requirements. Corpus-wide the requirement
  count rises by 18 and the length findings for this capability go from 7 to 0 at
  archive.
- **Code, installer, tests, docs:** no change. This is specification prose only, and no
  behaviour is altered, so nothing outside `openspec/` may change.
- **Gates:** this change's own `openspec validate <slug> --strict` must be `0`,
  `python3 -m unittest discover -t . -s tests` must stay green, and
  `python3 scripts/generate-phase-agents.py --check` must stay clean.
  `openspec validate --all --strict` still reports 84 length findings corpus-wide until
  this change archives, and stays red until the last batch lands; that is the series
  exit gate, not this change's gate, and this change does not claim it.
