# Proposal: condense-phase-agent-generation-specs

## Why

OpenSpec CLI 2.3.0 fails a requirement body longer than 500 characters under
`--strict`, and `openspec validate --all --strict` — the gate `AGENTS.md`
mandates — is red on the pre-existing corpus for that reason. Batches 1–6 of this
plan archived on 2026-12-10 and left **52** requirement-length findings across 5
capabilities plus **2** placeholder-`Purpose` findings, `24 passed` and `5 failed`
out of 29 items.

`phase-agent-generation` carries **6** of the 52 — `requirements[0]`, `[1]`,
`[2]`, `[4]`, `[5]` and `[6]` of its seven requirements — and one of the two
remaining placeholder `Purpose` sections. Only index 3, *Drift between sources and
generated files fails checks*, at 328 characters, is under the limit.

The threshold is a constant compiled into the CLI; no project setting relaxes it.
The six bodies state sound obligations — one authored body per controller-round
phase, what each adapter template may carry, a deterministic stdlib generator and
its output set, what the documentation must and must not say, one authored source
per native OpenCode role with its content preserved, and what each installer may
deploy — and only their shape is unreadable to 2.3.0.

This change is batch 7 of the twelve that restore a green strict corpus without
weakening an obligation.

## What Changes

- **Batch 7 of 12.** This change rewrites the six over-length requirements of
  `phase-agent-generation` and replaces its placeholder `## Purpose`.
- **Remedy.** Each requirement is condensed first, then split at a behaviour
  boundary where condensation alone cannot reach the limit. The MODIFIED
  requirement keeps its original name, its first behaviour, and **all** of its
  existing scenarios (17 in total, byte-identical); each behaviour moved out
  becomes an ADDED requirement stating one behaviour with one new scenario (13
  new). No requirement is renamed, deleted, or merged, and no obligation is
  dropped. The delta set is 6 MODIFIED + 13 ADDED = 19 deltas.
- **Why the bodies split at all.** The six live bodies measure 7,278 characters
  under the validator's own extraction (1.44× to 3.96× the limit). Their excess
  is enumerated content — three canonical phase paths, five body content classes,
  four client metadata sets, twenty-four outputs, twenty-one wrappers, six native
  role paths, six native role names, eight installed agent names — not duplicated
  rationale. Once every enumerated item and every prohibition is kept, five of the
  six bodies cannot be expressed in one 500-character body.
- **One requirement is under the limit and is untouched.** Index 3, *Drift between
  sources and generated files fails checks* (328 characters), keeps its live text
  and its two scenarios unchanged.
- **One direct main-spec edit.** `phase-agent-generation` opens with the
  placeholder line `TBD - created by archiving change add-phase-agent-generation.
  Update Purpose after archive.` A `## Purpose` in a delta is read only when the
  capability is created, so the repair is a direct edit to
  `openspec/specs/phase-agent-generation/spec.md`, confined to the `## Purpose`
  block; `## Requirements` is byte-identical.
- **Evidence discipline.** Every rewrite is proved by: a per-requirement length
  check under the validator's own body extraction; a scenario-preservation check
  the CLI also enforces as an ERROR for MODIFIED blocks; a modal audit showing the
  delta reproduces each rewritten requirement's live modal profile; and six
  obligation inventories in `design.md` mapping every original clause to the delta
  locus that now carries it.
- **Nothing operational moves.** The generator
  (`scripts/generate-phase-agents.py`), the canonical bodies under
  `core/phase-agents/`, the templates under `adapters/opencode/agent-templates/`,
  and the committed outputs under `adapters/opencode/agents/` are out of scope and
  unchanged. No modal conversion is made: every live clause was already modal, so
  strict validation forced none.

## Capabilities

### New Capabilities

None. Every delta in this change restates an existing requirement of an existing
capability.

### Modified Capabilities

**`phase-agent-generation`** — six requirements rewritten, 19 deltas:

| Requirement | Index | Live | Disposition | Deltas |
|---|---|---|---|---|
| `One canonical instruction body per phase` | 0 | 719 | split, 1 behaviour out | 2 |
| `Adapter templates carry only client-specific surface` | 1 | 1359 | split, 3 behaviours out | 4 |
| `Deterministic generation with generated-file markers` | 2 | 949 | split, 1 behaviour out | 2 |
| `Authored and generated files are documented` | 4 | 855 | split, 2 behaviours out | 3 |
| `Native role bodies have one authored source and preserve their content` | 5 | 1415 | split, 2 behaviours out | 3 |
| `Installed generated artifacts are the eight native agents` | 6 | 1981 | split, 4 behaviours out | 5 |

One requirement carries no length finding and is not touched:
`Drift between sources and generated files fails checks` (index 3, 328
characters, two scenarios).

## Impact

- **Specs (at archive):** one file under `openspec/specs/` —
  `phase-agent-generation/spec.md`. No other capability is touched.
- **Requirement inventory:** `phase-agent-generation` goes from 7 requirements to
  20 (7 − 6 replaced + 6 MODIFIED + 13 ADDED). Thirteen requirement names are
  added and no existing name is removed or renamed. All 17 existing scenarios of
  the six rewritten requirements survive byte-identically; the 2 scenarios of the
  untouched requirement stay live and absent from the delta; 13 new scenarios
  accompany the 13 added requirements. The corpus requirement count rises by 13.
- **Length findings:** this capability's 6 findings go to 0 at archive, the corpus
  from 52 to 46 across 4 capabilities, the placeholder count from 2 to 1
  (`plan-run-observability` remains).
- **Code, generator, tests, docs:** no change. This is specification prose plus one
  spec `## Purpose` block, so nothing outside `openspec/` may change and no
  canonical body, template, or generated agent output may change.
- **Gates:** this change's own `openspec validate <slug> --strict` must be `0`;
  `python3 -m unittest discover -t . -s tests` must stay green;
  `python3 scripts/generate-phase-agents.py --check` must stay clean.
  `openspec validate --all --strict` still reports 52 length findings corpus-wide
  until this change archives, and stays red until the last batch lands; that is
  the series exit gate, not this change's gate, and this change does not claim it.
