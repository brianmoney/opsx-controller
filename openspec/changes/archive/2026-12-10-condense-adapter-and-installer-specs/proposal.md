# Proposal: condense-adapter-and-installer-specs

## Why

OpenSpec CLI 2.3.0 fails a requirement body longer than 500 characters under
`--strict`, and `openspec validate --all --strict` — the gate `AGENTS.md` mandates —
is red on the pre-existing corpus for that reason. Batches 1–5 of this plan archived
on 2026-12-10 and left **60** requirement-length findings across 8 capabilities plus
**2** placeholder-`Purpose` findings, `22 passed` and `8 failed` out of 30 items.

The two unsupported adapters and the shared installer carry **8** of the 60:
`codex-cli-adapter` at `requirements[0]` and `[1]` of its two requirements,
`shared-orchestrator-installation` at `[0]`, `[1]`, `[2]` and `[3]` of its four, and
`universal-installer` at `[0]` and `[2]` of its three. Its index 1
(`Universal installer preserves existing adapter installers`, 281 characters) is
under the limit and is not rewritten. None of the three capabilities carries a
placeholder `Purpose`.

The threshold is a constant compiled into the CLI; no project setting relaxes it.
The eight bodies state sound obligations — which install modes exist and what each
writes, the exact retained Codex inventory, the shared payload's four artifacts and
their install locations, the model-resolution seeding and fail-closed aborts, the
two attribution tiers and the inherited exact-path exception, and what `--verify`,
`--dry-run`, and `--only` mean — and only their shape is unreadable to 2.3.0.

This change is batch 6 of the twelve that restore a green strict corpus without
weakening an obligation.

## What Changes

- **Batch 6 of 12.** This change rewrites the eight over-length requirements of the
  three capabilities: two in `codex-cli-adapter`, four in
  `shared-orchestrator-installation`, two in `universal-installer`.
- **Remedy.** Each requirement is condensed first, then split at a behaviour
  boundary where condensation alone cannot reach the limit: the MODIFIED
  requirement keeps its original name, its first behaviour, and **all** of its
  existing scenarios (46 in total across the three capabilities, byte-identical);
  each behaviour moved out becomes an ADDED requirement stating one behaviour with
  one new scenario (35 new). No requirement is renamed, deleted, or merged, and no
  obligation is dropped. The delta set is 8 MODIFIED + 35 ADDED = 43 deltas.
- **Why 43 bodies is the shape of the text, not a target.** The eight live bodies
  measure 16,152 characters under the validator's own extraction. Batches 2–5
  produced their delta sets at 332 to 415 live characters per body, so this batch's
  live total lands between 39 and 49 bodies at the established density; it authors
  43, averaging 358.5 characters per body. Two of the eight bodies (5,536 and 2,198
  characters) cannot be expressed in fewer than twelve and five bodies respectively
  at the hard 500-character limit, before any condensation.
- **One requirement in `universal-installer` is under the limit and is untouched.**
  Index 1, `Universal installer preserves existing adapter installers` (281
  characters), keeps its live text and its one scenario unchanged.
- **Nothing operational moves.** Installed surfaces, attribution tiers, installer
  scripts, and every path they write are out of scope and unchanged. This is
  specification prose only: no code, test, adapter, or installer file changes.
- **Three recorded modal conversions, no re-anchoring.** Three split-off bodies
  state an obligation the live text phrases indicatively (`its install is
  authoring-only … installs no executable at all`, `Tier 2 applies when …`, and
  `a universal install's dsh subtree carries …`). Strict validation requires
  `SHALL`/`MUST` in each ADDED requirement, so each of the three is converted to
  `SHALL NOT`/`SHALL attribute`/`SHALL carry` over the same predicate; every other
  body reproduces its live modal exactly. No live `SHALL` is moved onto a different
  predicate.
- **Evidence discipline.** Every rewrite is proved by: a per-requirement length
  check under the validator's own body extraction; a byte-exact
  scenario-preservation check across all three capabilities; a modal audit per
  capability and per requirement; a retained-path and diagnostic-string inventory
  covering every backticked path, filename, and quoted string in the eight live
  bodies; and three obligation coverage tables in `design.md`, one per capability,
  mapping every original clause to the delta locus that now carries it.

## Capabilities

### New Capabilities

None. Every delta in this change restates an existing requirement of an existing
capability.

### Modified Capabilities

**`codex-cli-adapter`** — two requirements rewritten, 9 deltas:

| Requirement | Index | Live | Disposition | Deltas |
|---|---|---|---|---|
| `Install script` | 0 | 2181 | split, 6 behaviours out | 7 |
| `Plugin manifest for marketplace distribution` | 1 | 634 | split, 1 behaviour out | 2 |

**`shared-orchestrator-installation`** — four requirements rewritten, 27 deltas:

| Requirement | Index | Live | Disposition | Deltas |
|---|---|---|---|---|
| `Installations resolve model configuration without the deterministic runner` | 0 | 1941 | split, 4 behaviours out | 5 |
| `Each shared-payload adapter install deploys exactly the declared retained inventory` | 1 | 2198 | split, 5 behaviours out | 6 |
| `Shared payload installation is idempotent and verifiable` | 2 | 916 | split, 2 behaviours out | 3 |
| `Retired installed copies are removed only by attribution and a source-absent copy is kept` | 3 | 5536 | split, 12 behaviours out | 13 |

**`universal-installer`** — two requirements rewritten, 7 deltas:

| Requirement | Index | Live | Disposition | Deltas |
|---|---|---|---|---|
| `Universal installer supports selection and verification flags` | 0 | 1437 | split, 2 behaviours out | 3 |
| `Universal installer deploys every adapter and the retained shared payload` | 2 | 1309 | split, 3 behaviours out | 4 |

One requirement carries no length finding and is not touched: `Universal installer
preserves existing adapter installers` (index 1, 281 characters, one scenario).

## Impact

- **Specs (at archive):** three files under `openspec/specs/` —
  `codex-cli-adapter/spec.md`, `shared-orchestrator-installation/spec.md` and
  `universal-installer/spec.md`. No other capability is touched.
- **Requirement inventory:** `codex-cli-adapter` goes from 2 requirements to 9
  (2 − 2 replaced + 2 MODIFIED + 7 ADDED); `shared-orchestrator-installation` from
  4 to 27 (4 − 4 + 4 + 23); `universal-installer` from 3 to 8 (3 − 2 + 2 + 5).
  Thirty-five requirement names are added across the three capabilities and no
  existing name is removed or renamed. All 46 existing scenarios of the eight
  rewritten requirements survive verbatim; 35 new scenarios accompany the 35 added
  requirements. The corpus requirement count rises by 35.
- **Length findings:** these three capabilities' 8 findings go to 0 at archive, the
  corpus from 60 to 52 across 5 capabilities (`phase-agent-generation` 6,
  `plan-authoring-guidance` 9, `plan-handoff-gate` 18, `plan-run-observability` 9,
  `reviewer-corrective-handoff` 10), and the placeholder count stays 2.
- **Code, installer, tests, docs:** no change. This is specification prose only, so
  nothing outside `openspec/changes/condense-adapter-and-installer-specs/` may
  change at authoring time, and at archive only the three capability spec files.
- **Gates:** this change's own `openspec validate <slug> --strict` must be `0`,
  `python3 -m unittest discover -t . -s tests` must stay green, and
  `python3 scripts/generate-phase-agents.py --check` must stay clean.
  `openspec validate --all --strict` still reports 60 length findings corpus-wide
  until this change archives, and stays red until the last batch lands; that is the
  series exit gate, not this change's gate, and this change does not claim it.
