# Proposal: condense-single-long-requirement-specs

## Why

OpenSpec CLI 2.3.0, installed 2026-12-10, treats a requirement body longer than
500 characters as a strict-mode failure. `openspec validate --all --strict` — the
gate `AGENTS.md` mandates — therefore exits `1` with `Totals: 8 passed, 22 failed
(30 items)`; before this change existed the same command read `7 passed, 22 failed
(29 items)`. Finding F1 of
`reconcile-agent-first-documentation-and-verify-execution`
recorded that and deferred it to a follow-up change.

98 requirement bodies across 22 capabilities are over the limit. No project
setting can relax it: the threshold is a constant compiled into the CLI. The
obligations themselves are sound; only their shape is unreadable to 2.3.0.

This change is the first of twelve that restore a green strict corpus without
weakening a single obligation.

## What Changes

- **Batch 1 of 12.** This change rewrites the eight over-length requirements of the
  eight capabilities that carry exactly one each. Seven are retirement or
  supersession statements; the eighth, `dsh-adapter`, is a live installer
  contract — two install modes, `--verify` and `--dry-run`, marker-based removal,
  reporting, and the usage failure — backed by a live `adapters/dsh/install.sh`,
  and it is this batch's largest body and densest split. Exercising the procedure
  on that live text is deliberate: it is the reason the series can trust the
  procedure on the behavioural capabilities in batches 2–12. Those eight
  capabilities hold eight of the 98 over-length requirements; the other fourteen
  are named as planned successors in `design.md` D3.
- **Remedy.** Each over-length requirement is condensed to at most 500
  characters, or split at a behaviour boundary into one MODIFIED requirement that
  keeps the original name and all of its existing scenarios, plus one or more
  ADDED requirements that each state one behaviour. Nothing is deleted, renamed,
  or downgraded.
- **Two placeholder Purposes.** `plan-manifest-lifecycle` and `plan-operator-cli`
  still carry `openspec archive`'s placeholder Purpose, which 2.3.0 also fails
  under `--strict`. Both are replaced by a real Purpose, by direct main-spec edit
  as the CLI instructs, in the same change that rewrites those two spec files.
- **Evidence discipline.** Every rewrite is proved by: a per-requirement
  length check under the validator's own body extraction, a scenario-name
  preservation check the CLI also enforces as an ERROR, and an obligation
  inventory in `design.md` that maps every original `SHALL`/`MUST` clause to the
  paragraph or scenario that now carries it.

## Capabilities

### New Capabilities

None. Every delta in this change restates an existing requirement of an existing
capability.

### Modified Capabilities

Each gets MODIFIED deltas, and ADDED deltas where a requirement is split:

- `adapter-aware-plan-compilation` — 1 requirement, split in 2 deltas.
- `bounded-compile-prompt-context` — 1 requirement, condensed in 1 delta.
- `dsh-adapter` — 1 requirement, split in 4 deltas.
- `durable-plan-supervision` — 1 requirement, split in 2 deltas.
- `orchestrator-module-layout` — 1 requirement, split in 2 deltas.
- `per-change-conclusion-command` — 1 requirement, split in 2 deltas.
- `plan-manifest-lifecycle` — 1 requirement condensed, plus a direct Purpose edit.
- `plan-operator-cli` — 1 requirement condensed, plus a direct Purpose edit.

## Impact

- **Specs (at archive):** the eight `openspec/specs/<capability>/spec.md` files
  above. No other capability is touched by this change.
- **Requirement inventory:** seven new requirement names are added and no existing
  name is removed or renamed. Every existing scenario name survives verbatim.
- **Code, installer, tests, docs:** no change. This is specification prose only,
  and no behaviour is altered, so nothing outside `openspec/` may change.
- **Gates:** this change's own `openspec validate <slug> --strict` must be `0`,
  `python3 -m unittest discover -t . -s tests` must stay green, and
  `python3 scripts/generate-phase-agents.py --check` must stay clean.
  `openspec validate --all --strict` stays red until the last batch lands; that is
  the series exit gate, not this change's gate, and this change does not claim it.
