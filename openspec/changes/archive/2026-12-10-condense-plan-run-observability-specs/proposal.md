# Proposal: condense-plan-run-observability-specs

## Why

OpenSpec CLI 2.3.0 fails a requirement body longer than 500 characters under
`--strict`, and `openspec validate --all --strict` — the gate `AGENTS.md` mandates —
is red on the pre-existing corpus for that reason. Batches 1–10 of this plan
archived on 2026-12-10 and left **19** requirement-length findings across **2**
capabilities plus **1** placeholder-`Purpose` finding, `27 passed` and `2 failed`
out of 29 items.

`plan-run-observability` carries **9** of the 19 and the corpus' only remaining
placeholder `Purpose`. The nine findings are at `requirements[0]`, `[1]`, `[2]`,
`[7]`, `[8]`, `[9]`, `[10]`, `[14]` and `[15]` of its 16 requirements; the
placeholder is the line `TBD - created by archiving change
2026-07-05-define-plan-run-telemetry-schema. Update Purpose after archive.` at
`overview` line 4.

The threshold is a constant compiled into the CLI; no project setting relaxes it.
The nine bodies state sound obligations — how a versioned pricing catalog is
shaped, validated, and resolved; which plan, change, cost, stage, and
model-combination figures a read-only aggregator reports; which leaderboard entry
fields exist; how supervisor-family usage is kept out of the legacy leaderboard;
and what an offline aggregation does without a supervisor — and only their shape
is unreadable to 2.3.0.

This change is batch 11 of the twelve that restore a green strict corpus without
weakening an obligation. It is the last batch that repairs a placeholder
`Purpose`.

## What Changes

- **Batch 11 of 12.** This change rewrites the nine over-length requirements of
  `plan-run-observability`: indices 0, 1, 2, 7, 8, 9, 10, 14 and 15.
- **Remedy.** Each requirement is condensed first, then split at a behaviour
  boundary, because condensation alone cannot reach the limit: the nine live
  bodies measure 8,962 characters under the validator's own extraction (1.35× to
  3.98× the limit) and their excess is enumerated content — the 13 catalog entry
  fields, the eight load-time validation conditions, the 13 per-change metric
  fields, the eight leaderboard entry figures, the eleven plan-level metrics — not
  duplicated rationale. The MODIFIED requirement keeps its original name, its
  first behaviour, and **all** of its existing scenarios (27 in total,
  byte-identical); each behaviour moved out becomes an ADDED requirement stating
  one behaviour with one new scenario (21 new). No requirement is renamed,
  deleted, or merged, and no obligation is dropped. The delta set is 9 MODIFIED +
  21 ADDED = 30 deltas.
- **The centre of gravity.** *Pricing catalog stores versioned model pricing
  entries* (1,991) keeps the file location, the `[catalog]` metadata section, and
  the `[[entries]]` array at 257 characters and yields four ADDED requirements:
  the six required fields, the seven optional fields, the per-billing-mode
  population rules, and the latest-`effective_date` precedence.
  *Model-combination leaderboard groups by stage role* (1,018) keeps its four
  groupings at 461 characters and yields two: the eight entry figures, and the
  full-combination admission rule.
- **One direct main-spec edit.** `plan-run-observability` opens with the sentence
  `openspec archive` writes for a new capability. A `## Purpose` in a delta is
  read only when the capability is created, so the repair is a direct edit to
  `openspec/specs/plan-run-observability/spec.md`, confined to the `## Purpose`
  block; `## Requirements` is byte-identical.
- **Seven requirements are not touched.** Indices 3 (267), 4 (214), 5 (400), 6
  (290), 11 (277), 12 (486) and 13 (482) carry no finding; they keep their live
  text and their 11 scenarios, and none of them appears in the delta.
- **Evidence discipline.** Every rewrite is proved by: a per-requirement length
  check under the validator's own body extraction; a scenario-preservation check
  the CLI also enforces as an ERROR for MODIFIED blocks; a modal audit that shows
  the delta carries the live profile's `SHALL NOT`, `MUST`, and `MUST NOT` counts
  and accounts for every difference; and nine obligation coverage tables mapping
  every original clause to the delta locus that now carries it, including a
  complete inventory of the leaderboard entry fields and the rates they name.
- **Nothing operational moves.** The pricing catalog, the aggregator, the
  telemetry contract, and every leaderboard field are described, not changed. The
  plan puts all of them out of scope.

## Capabilities

### New Capabilities

None. Every delta in this change restates an existing requirement of an existing
capability.

### Modified Capabilities

**`plan-run-observability`** — nine requirements rewritten, 30 deltas:

| Requirement | Index | Live | Disposition | Deltas |
|---|---|---|---|---|
| `Pricing catalog stores versioned model pricing entries` | 0 | 1991 | split, 4 behaviours out | 5 |
| `Pricing catalog loader validates entries at load time` | 1 | 1139 | split, 3 behaviours out | 4 |
| `Pricing catalog resolver returns typed results for known and unknown models` | 2 | 862 | split, 2 behaviours out | 3 |
| `Plan-level metrics include completion and cost breakdown` | 7 | 1005 | split, 3 behaviours out | 4 |
| `Change-level metrics derive status from state and telemetry together` | 8 | 675 | split, 1 behaviour out | 2 |
| `Cost aggregates separate estimated from unresolved and unknown costs` | 9 | 717 | split, 2 behaviours out | 3 |
| `Model-combination leaderboard groups by stage role` | 10 | 1018 | split, 2 behaviours out | 3 |
| `Supervisor-family role usage is excluded from the legacy model leaderboard projection` | 14 | 748 | split, 2 behaviours out | 3 |
| `Offline metrics aggregation carries no supervisor-ledger dependency` | 15 | 807 | split, 2 behaviours out | 3 |

The per-index delta counts sum to 30: 5 + 4 + 3 + 4 + 2 + 3 + 3 + 3 + 3.

No requirement is condensed in place in this batch: every one of the nine still
exceeds 500 characters after condensing, because its excess is an enumeration the
plan's rule 3 protects.

## Impact

- **Specs (at archive):** one file under `openspec/specs/` —
  `plan-run-observability/spec.md`, whose `## Purpose` this change edits directly
  and whose nine requirement bodies the delta replaces. No other capability is
  touched.
- **Requirement inventory:** `plan-run-observability` goes from 16 requirements to
  37 (16 − 9 replaced + 9 MODIFIED + 21 ADDED). Twenty-one requirement names are
  added and no existing name is removed or renamed. All 27 existing scenarios of
  the nine rewritten requirements survive byte-identically; the 11 scenarios of
  the seven untouched requirements stay live and absent from the delta; 21 new
  scenarios accompany the 21 added requirements, so the capability's scenario
  count rises from 38 to 59.
- **Length findings:** this change clears the capability's **9** findings at
  archive, leaving **0** for `plan-run-observability`; the corpus goes from 19 to
  **10** across one capability (`reviewer-corrective-handoff`), and the
  placeholder count is already **0** after this change's `Purpose` edit, down from
  1.
- **Code, installer, tests, docs:** no change. This is specification prose plus one
  spec `## Purpose` block, and no behaviour is altered, so nothing outside
  `openspec/changes/condense-plan-run-observability-specs/` and that one
  `## Purpose` block may change.
- **Gates:** this change's own `openspec validate <slug> --strict` must be `0`,
  `python3 -m unittest discover -t . -s tests` must stay green, and
  `python3 scripts/generate-phase-agents.py --check` must stay clean.
  `openspec validate --all --strict` still reports 19 length findings corpus-wide
  until this change archives, and stays red until batch 12 lands; that is the
  series exit gate, not this change's gate, and this change does not claim it.
