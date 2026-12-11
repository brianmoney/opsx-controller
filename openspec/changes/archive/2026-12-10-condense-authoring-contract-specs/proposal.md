# Proposal: condense-authoring-contract-specs

## Why

OpenSpec CLI 2.3.0 fails a requirement body longer than 500 characters under
`--strict`, and `openspec validate --all --strict` — the gate `AGENTS.md` mandates —
is red on the pre-existing corpus for that reason. Batches 1, 2, 3 and 4 of this
plan archived on 2026-12-10 and left **69** requirement-length findings across 11
capabilities plus 3 placeholder-`Purpose` findings, `18 passed` and `11 failed`
out of 29 items.

The three authoring-contract capabilities carry **9** of the 69:
`claude-code-plan-authoring` at `requirements[1]`, `[2]` and `[3]` of its four
requirements, `conductor-delegation-contract` at `requirements[0]`, `[1]` and
`[3]` of its four, and `task-completeness-gates` at `requirements[1]`, `[2]` and
`[4]` of its five. `claude-code-plan-authoring` also carries one of the three
remaining placeholder `Purpose` sections.

The threshold is a constant compiled into the CLI; no project setting relaxes it.
The nine bodies state sound obligations — what the Claude authoring surface
packages and refuses, how a conductor chooses a command form its delegate may
run, what a delegate denial means, which model-level routes exist, when the
controller withholds review advancement, what the reviewer must fail, and what
`status=implemented` reports — and only their shape is unreadable to 2.3.0.

This change is batch 5 of the twelve that restore a green strict corpus without
weakening an obligation.

## What Changes

- **Batch 5 of 12.** This change rewrites the nine over-length requirements of
  the three authoring-contract capabilities: three in
  `claude-code-plan-authoring`, three in `conductor-delegation-contract`, three
  in `task-completeness-gates`.
- **Remedy.** Each requirement is condensed first, then split at a behaviour
  boundary where condensation alone cannot reach the limit: the MODIFIED
  requirement keeps its original name, its first behaviour, and **all** of its
  existing scenarios (29 in total, byte-identical); each behaviour moved out
  becomes an ADDED requirement stating one behaviour with one new scenario (13
  new). No requirement is renamed, deleted, or merged, and no obligation is
  dropped. The delta set is 9 MODIFIED + 13 ADDED = 22 deltas.
- **One requirement in each capability that is under the limit is untouched.**
  `claude-code-plan-authoring` index 0 (384), `conductor-delegation-contract`
  index 2 (264) and `task-completeness-gates` indices 0 (398) and 3 (427) keep
  their live text and their 7 scenarios unchanged.
- **One direct main-spec edit.** `claude-code-plan-authoring` opens with the
  placeholder line `TBD - created by archiving change
  add-claude-code-plan-authoring. Update Purpose after archive.` A `## Purpose`
  in a delta is read only when the capability is created, so the repair is a
  direct edit to `openspec/specs/claude-code-plan-authoring/spec.md`, confined to
  the `## Purpose` block; `## Requirements` is byte-identical.
- **Evidence discipline.** Every rewrite is proved by: a per-requirement length
  check under the validator's own body extraction; a scenario-preservation check
  the CLI also enforces as an ERROR for MODIFIED blocks; a modal audit that shows
  each capability's delta carries exactly the live modal profile of the
  requirements it replaces; and three obligation inventories in `design.md`, one
  per capability, mapping every original clause to the delta locus that now
  carries it.
- **Nothing operational moves.** Delegation semantics, gate evaluation, and every
  adapter's installed surfaces are out of scope and unchanged. No modal
  conversion is made: every live clause was already modal, so strict validation
  forced none.

## Capabilities

### New Capabilities

None. Every delta in this change restates an existing requirement of an existing
capability.

### Modified Capabilities

**`claude-code-plan-authoring`** — three requirements rewritten, 8 deltas:

| Requirement | Index | Live | Disposition | Deltas |
|---|---|---|---|---|
| `Claude-authored plans follow the shared machine-read convention` | 1 | 1024 | split, 2 behaviours out | 3 |
| `Claude authoring reports validation truthfully` | 2 | 854 | split, 2 behaviours out | 3 |
| `Claude authoring packaging ships no execution executable` | 3 | 710 | split, 1 behaviour out | 2 |

**`conductor-delegation-contract`** — three requirements rewritten, 6 deltas:

| Requirement | Index | Live | Disposition | Deltas |
|---|---|---|---|---|
| `A conductor names only command forms its delegate may run` | 0 | 1037 | condense in place | 1 |
| `A conductor treats a delegate denial as its own dispatch defect` | 1 | 898 | split, 1 behaviour out | 2 |
| `The conductor contract covers the two supported model-level routes` | 3 | 1202 | split, 2 behaviours out | 3 |

**`task-completeness-gates`** — three requirements rewritten, 8 deltas:

| Requirement | Index | Live | Disposition | Deltas |
|---|---|---|---|---|
| `Controller gates implement advancement on task completeness` | 1 | 1136 | split, 2 behaviours out | 3 |
| `Reviewer enforces task completeness` | 2 | 942 | split, 2 behaviours out | 3 |
| `Implementer reports verified round progress without self-certifying change completeness` | 4 | 799 | split, 1 behaviour out | 2 |

Three requirements carry no length finding and are not touched:
`Claude Code can author one implementation-plan document` (index 0, 384),
`A conductor never substitutes a wider-permission agent for a gate` (index 2,
264), `Manual task marker convention` and `Archiver exempts manual tasks and
reports an operator checklist` (indices 0 and 3, 398 and 427).

## Impact

- **Specs (at archive):** three files under `openspec/specs/` —
  `claude-code-plan-authoring/spec.md`, `conductor-delegation-contract/spec.md`
  and `task-completeness-gates/spec.md`. No other capability is touched.
- **Requirement inventory:** `claude-code-plan-authoring` goes from 4
  requirements to 9 (4 − 3 replaced + 3 MODIFIED + 5 ADDED);
  `conductor-delegation-contract` from 4 to 7 (4 − 3 + 3 + 3);
  `task-completeness-gates` from 5 to 10 (5 − 3 + 3 + 5). Thirteen requirement
  names are added across the three capabilities and no existing name is removed
  or renamed. All 29 existing scenarios of the nine rewritten requirements
  survive verbatim; 13 new scenarios accompany the 13 added requirements. The
  corpus requirement count rises by 13.
- **Length findings:** these three capabilities' 9 findings go to 0 at archive,
  the corpus from 69 to 60 across 8 capabilities, and the placeholder count from
  3 to 2 (`phase-agent-generation` and `plan-run-observability` remain).
- **Code, installer, tests, docs:** no change. This is specification prose plus
  one spec `## Purpose` block, and no behaviour is altered, so nothing outside
  `openspec/` may change.
- **Gates:** this change's own `openspec validate <slug> --strict` must be `0`,
  `python3 -m unittest discover -t . -s tests` must stay green, and
  `python3 scripts/generate-phase-agents.py --check` must stay clean.
  `openspec validate --all --strict` still reports 69 length findings corpus-wide
  until this change archives, and stays red until the last batch lands; that is
  the series exit gate, not this change's gate, and this change does not claim
  it.
