# Proposal: relax-ship-review-gate

## Why

`/opsx-ship` currently requires a fresh, clean review: any `critical`,
`warning`, or `note` finding loops back through implement → verify → review and
consumes retry budget. In practice most rounds surface advisory findings —
partial coverage, a missing test, a design note — that do not jeopardize the
change, yet the conductor is forced to burn a corrective round on each one and
can fail a sound change when the budget runs out.

The deterministic planner already models the desired policy through its
`skip_warning` / `skip_suggestion` gate, which treats only `critical` findings
as blocking. The interactive conductor has no equivalent latitude.

## What Changes

- Redefine the `/opsx-ship` archive gate as `critical`-only: a `critical`
  finding is blocking; `warning` and `note` findings are advisory and never
  block archive on their own.
- Give the conductor discretion to spend a corrective round on an advisory
  finding it judges material, within the existing retry budget; it is never
  required to.
- Treat a reviewer `verdict` of `fail` as advisory when its only findings are
  `warning` or `note`, so a strict reviewer cannot stall the conductor.
- Record advisory findings in the conductor's final delegation ledger as the
  run's notes when it archives despite them.
- Regenerate the four committed command surfaces and the hand-authored OpenCode
  conductor agent body from the canonical contract.

`opsx-plan`, `opsx-run`, the reviewer worker contract, and the core controller
contract are deliberately unchanged; the deterministic paths keep their strict
default and their existing `--skip-warning` / `--skip-suggestion` opt-out.

## Impact

- Affected spec: `openspec/specs/per-change-conclusion-command`
- Affected code: `core/commands/opsx-ship.md`,
  `adapters/opencode/agents/opsx-ship.md`, the generated `/opsx-ship` surfaces,
  and the adapter contract tests.
- No state, telemetry, manifest, or orchestrator behavior changes.
