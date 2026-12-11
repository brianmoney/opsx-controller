# Proposal: condense-adapter-model-configuration-specs

## Why

OpenSpec CLI 2.3.0 fails a requirement body longer than 500 characters under
`--strict`, and `openspec validate --all --strict` — the gate `AGENTS.md` mandates —
is red on the pre-existing corpus for that reason alone. Batch 1 of this plan
archived on 2026-12-10 and left **90** requirement-length findings across 14
capabilities. `adapter-model-configuration` carries **6** of them — the largest
single-capability block in this plan's phase — at `requirements[0]`, `[2]`, `[3]`,
`[5]`, `[6]` and `[7]`, with bodies of 1177 to 1931 characters.

The threshold is a constant compiled into the CLI; no project setting relaxes it.
Those six bodies state sound obligations — the precedence ladder, the variant
ladder, the two configuration file locations, the seeded-file rule, and both
fail-closed exit meanings — and only their shape is unreadable to 2.3.0.

This change is batch 2 of the twelve that restore a green strict corpus without
weakening an obligation.

## What Changes

- **Batch 2 of 12.** This change rewrites the six over-length requirements of
  `adapter-model-configuration`, the capability that states how a `(adapter, role)`
  model is resolved, where it is configured, and how an install fails closed when
  it cannot resolve one. It is the operator's most-read contract in this series.
- **Remedy.** Each of the six is condensed first, then split at a behaviour
  boundary: the MODIFIED requirement keeps its original name and **all** of its
  existing scenarios (44 in total, byte-identical), and each behaviour moved out
  becomes an ADDED requirement stating one behaviour with one new scenario (16
  new). No requirement is renamed, deleted, or merged, and no obligation is
  dropped. The delta set is 6 MODIFIED + 16 ADDED = 22 deltas.
- **Evidence discipline.** Every rewrite is proved by: a per-requirement length
  check under the validator's own body extraction; a scenario-preservation check
  the CLI also enforces as an ERROR for MODIFIED blocks; and an obligation
  inventory in `design.md` that maps every original clause — each ladder rung,
  each file location, the seeding rule, the precedence rule, and both non-zero
  exit meanings — to the paragraph or scenario that now carries it.
- **Nothing operational moves.** The precedence ladder, the two file locations,
  the seeding rule, both exit meanings, `lib/models/`,
  `scripts/models_config.py`, and the README section that documents them are out
  of scope and unchanged.

## Capabilities

### New Capabilities

None. Every delta in this change restates an existing requirement of an existing
capability.

### Modified Capabilities

`adapter-model-configuration` — six requirements rewritten, 22 deltas:

| Requirement | Disposition | Deltas |
|---|---|---|
| `Model resolution follows a defined precedence order` | split | 3 |
| `Resolved identifiers are validated against adapter identifier syntax` | split | 4 |
| `Resolved models are activated for the whole orchestrator process` | split | 2 |
| `Adapter installers resolve models through the resolver` | split | 5 |
| `Model configuration resolves without the deterministic runner` | split | 4 |
| `Model selection is stored per adapter and per role for the native roles` | split | 4 |

The two remaining requirements of the capability —
`Model resolution degrades safely on missing or malformed input` (415 characters)
and `Unresolved roles fail closed before dispatch` (375) — are under the limit and
are not touched.

## Impact

- **Specs (at archive):** one file, `openspec/specs/adapter-model-configuration/spec.md`.
  No other capability is touched by this change.
- **Requirement inventory:** the capability goes from 8 requirements to 23. Sixteen
  requirement names are added and no existing name is removed or renamed. All 44
  existing scenarios of the six rewritten requirements survive verbatim; 16 new
  scenarios accompany the 16 added requirements.
- **Code, installer, tests, docs:** no change. This is specification prose only,
  and no behaviour is altered, so nothing outside `openspec/` may change;
  `lib/models/` and `scripts/models_config.py` are untouched.
- **Gates:** this change's own `openspec validate <slug> --strict` must be `0`,
  `python3 -m unittest discover -t . -s tests` must stay green, and
  `python3 scripts/generate-phase-agents.py --check` must stay clean.
  `openspec validate --all --strict` still reports 90 length findings corpus-wide
  until this change archives, and stays red until the last batch lands; that is
  the series exit gate, not this change's gate, and this change does not claim it.
