# Proposal: condense-plan-authoring-guidance-specs

## Why

OpenSpec CLI 2.3.0 fails a requirement body longer than 500 characters under
`--strict`, and `openspec validate --all --strict` — the gate `AGENTS.md`
mandates — is red on the pre-existing corpus for that reason. Batches 1–7 of this
plan archived on 2026-12-10 and left **46** requirement-length findings across 4
capabilities plus **1** placeholder-`Purpose` finding, `25 passed` and `4 failed`
out of 29 items.

`plan-authoring-guidance` carries **9** of the 46 — `requirements[0]`, `[4]`,
`[5]`, `[6]`, `[7]`, `[8]`, `[9]`, `[10]` and `[12]` of its thirteen
requirements — and owns the corpus' longest requirement body: *Plan authoring is
self-checked by a read-only structural validator*, at 4,547 characters, 9.1× the
limit. The four under-limit requirements are index 1 (488), index 2 (480), index
3 (406) and index 11 (300).

This capability is the reference every plan author reads: it defines the plan
document the whole controller writes to, the validator that checks it, the
`human_gates` and `split_authorizations` frontmatter, the acceptance tiers, the
task marker, and the convergence rule. Its nine long bodies state sound
obligations; only their shape is unreadable to 2.3.0.

This change is batch 8 of the twelve that restore a green strict corpus without
weakening an obligation.

## What Changes

- **Batch 8 of 12.** This change rewrites the nine over-length requirements of
  `plan-authoring-guidance`.
- **Remedy.** Each requirement is condensed first, then split at a behaviour
  boundary where condensation alone cannot reach the limit. The MODIFIED
  requirement keeps its original name, its first behaviour, and **all** of its
  existing scenarios (45 in total, byte-identical); each behaviour moved out
  becomes an ADDED requirement stating one behaviour with one new scenario (39
  new). No requirement is renamed, deleted, or merged, and no obligation is
  dropped. The delta set is 9 MODIFIED + 39 ADDED = 48 deltas.
- **Why the bodies split at all.** The nine live bodies measure 14,910
  characters under the validator's own extraction (1.6× to 9.1× the limit) and
  their excess is enumerated content — the seven-section set, six change-body
  fields, nine validator check families, the `split_authorizations` exactness
  rules, and the five acceptance-surface families — not duplicated rationale.
  Once every enumerated item and prohibition is kept, none of the nine bodies
  fits one 500-character body: the smallest delivered group is 758 characters
  across two bodies (index 5) and the largest 4,776 across sixteen (index 12).
- **The centre of gravity.** *Plan authoring is self-checked by a read-only
  structural validator* (4,547) becomes sixteen requirements: the read-only
  validator and its two entry points (MODIFIED, 333), the section set, the change
  heading, the change-body fields, the dependency graph, `human_gates`,
  acceptance tiers, three `split_authorizations` groups, the proof limits, the
  ownership of completeness, the reference's statement of the proof, diagnostics
  and exit status, the no-effect rules, and the no-compile prohibition. Every one
  of the body's 42 rules is placed in exactly one of them, and the design records
  the boundary rationale for each.
- **Nine requirements are under the limit and are untouched**, including
  *The reference documents per-node tiers and stage parity* (index 11, 300).
- **No direct `openspec/specs/` edit.** Unlike batches 1, 5 and 7, this
  capability has no placeholder `## Purpose`, so this batch writes no file under
  `openspec/specs/`.
- **Evidence discipline.** Every rewrite is proved by: a per-requirement length
  check under the validator's own body extraction; a scenario-preservation check
  the CLI also enforces as an ERROR for MODIFIED blocks; a modal audit accounting
  for every difference from the live modal profile; and nine obligation
  inventories in `design.md` mapping every original clause to the delta locus that
  now carries it.
- **Nothing operational moves.** The validator (`scripts/opsx-validate`), the
  authoring reference (`core/plan-authoring.md`), and the plan corpus under
  `openspec/plans/` are out of scope and unchanged.

## Capabilities

### New Capabilities

None. Every delta in this change restates an existing requirement of an existing
capability.

### Modified Capabilities

**`plan-authoring-guidance`** — nine requirements rewritten, 48 deltas:

| Requirement | Index | Live | Disposition | Deltas |
|---|---|---|---|---|
| `The reference defines the plan-authoring contract` | 0 | 937 | split, 2 behaviours out | 3 |
| `The reference documents the manual task marker` | 4 | 822 | split, 2 behaviours out | 3 |
| `Repository documentation points plan authoring at the shared reference` | 5 | 795 | split, 1 behaviour out | 2 |
| `Plan frontmatter declares human gates` | 6 | 1313 | split, 3 behaviours out | 4 |
| `Authors record advisory sizing and may preauthorize exact split replacements` | 7 | 1926 | split, 5 behaviours out | 6 |
| `Sizing observations are advisory and acceptance has a per-node override` | 8 | 1403 | split, 4 behaviours out | 5 |
| `Change authoring enumerates the acceptance surface before writing` | 9 | 1642 | split, 3 behaviours out | 4 |
| `The reference documents fix while narrowing and no round caps` | 10 | 1525 | split, 4 behaviours out | 5 |
| `Plan authoring is self-checked by a read-only structural validator` | 12 | 4547 | split, 15 behaviours out | 16 |

Four requirements carry no length finding and are not touched: *The reference
distinguishes command namespaces and current OpenSpec facts* (index 1, 488),
*The reference guides loop-aware plan scoping and validation* (index 2, 480),
*Every adapter installs the reference in discoverable support paths* (index 3,
406), and *The reference documents per-node tiers and stage parity* (index 11,
300).

## Impact

- **Specs (at archive):** one file under `openspec/specs/` —
  `plan-authoring-guidance/spec.md`. No other capability is touched.
- **Requirement inventory:** `plan-authoring-guidance` goes from 13 requirements
  to 52 (13 − 9 replaced + 9 MODIFIED + 39 ADDED). Thirty-nine requirement names
  are added and no existing name is removed or renamed. All 45 existing scenarios
  of the nine rewritten requirements survive byte-identically; the 10 scenarios of
  the four untouched requirements stay live and absent from the delta; 39 new
  scenarios accompany the 39 added requirements. The capability's requirement
  count rises by 39 and the corpus requirement count rises by the same 39.
- **Length findings:** this capability's 9 findings go to 0 at archive, the corpus
  from 46 to 37 across 3 capabilities (`plan-handoff-gate` 18,
  `plan-run-observability` 9, `reviewer-corrective-handoff` 10), and the
  placeholder count stays at 1 (`plan-run-observability`).
- **Code, validator, tests, docs:** no change. This is specification prose only,
  so nothing outside `openspec/changes/condense-plan-authoring-guidance-specs/`
  may change, and no file under `openspec/specs/`, `openspec/plans/`,
  `scripts/`, `core/`, `lib/`, `tests/`, `adapters/`, or `install.sh` may change.
- **Gates:** this change's own `openspec validate <slug> --strict` must be `0`;
  `python3 -m unittest discover -t . -s tests` must stay green;
  `python3 scripts/generate-phase-agents.py --check` must stay clean.
  `openspec validate --all --strict` still reports 46 length findings corpus-wide
  until this change archives, and stays red until the last batch lands; that is
  the series exit gate, not this change's gate, and this change does not claim it.
