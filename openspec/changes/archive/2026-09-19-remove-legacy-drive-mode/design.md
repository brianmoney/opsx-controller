## Context

See proposal.md - Why. The orchestrator already dispatches phase workers
directly when the manifest configures all three stage invokes. What remains is
the legacy alternative: a single `invoke` command, an `max_attempts` retry key,
and a `drive` stage branch that let a partially configured manifest fall back to
nested `/opsx-drive`. `ADAPTER_DEFAULTS` still carried an `invoke` value for the
`codex-cli` adapter, so a Codex plan silently resolved to the removed drive
surface instead of reporting missing configuration.

## Goals / Non-Goals

**Goals:**
- Direct dispatch is the only execution model; a manifest that cannot satisfy it
  is rejected before any worker is spawned.
- The rejection message names all three required keys so the operator can repair
  the manifest without discovering the legacy fallback.
- Generated manifest guidance and the sample manifest no longer mention
  `invoke` or `max_attempts`.

**Non-Goals:**
- Building a Codex direct-dispatch path (Codex plan-run stays unsupported).
- Changing the strict review gate, round budgets, or `opsx-run` behavior.
- Removing the worker agents or the legacy command surfaces handled by
  `remove-legacy-command-surfaces`.

## Decisions

- **Validate once at plan load, not per stage.** `load_plan` computes the
  missing set and raises before the run loop starts. Per-stage checks would let
  a run partially execute before discovering an incomplete manifest.
  Alternative considered: check at dispatch and skip the legacy branch;
  rejected because it defers a configuration error into a partial run.
- **Name all three keys, not only the missing ones.** The error lists
  `implement_invoke`, `review_invoke`, and `archive_invoke` regardless of which
  are absent, so the message is a complete repair instruction. Alternative:
  name only the missing keys; rejected because operators read the partial list
  as a hint to reach for the removed fallback.
- **Remove the legacy keys outright, with no inert shim.** A manifest that still
  sets `invoke` or `max_attempts` fails closed rather than being accepted and
  ignored, which surfaces stale manifests instead of hiding them. Alternative:
  accept-and-ignore for compatibility; rejected because it preserves the
  ambiguity this change removes.
- **Centralize the three-key predicate.** `planref.is_direct_mode(cfg)`
  defines direct mode once; plan loading, the run loop, and the tests share that
  definition so they cannot drift.
- **Codex ships no direct invokes and fails closed.** Codex plan-run is a
  non-goal, so the adapter defines no `invoke` default and a Codex manifest
  without stage invokes receives the same named-key error. Alternative:
  implement Codex direct dispatch; rejected as out of scope.

## Risks / Trade-offs

- [Existing operator manifests set `invoke`/`max_attempts` and stop loading] →
  The fail-closed error names all three keys; migration is to declare the stage
  invokes (opencode and claude-code supply them from `ADAPTER_DEFAULTS`) and use
  plan-owned round budgets in place of `max_attempts`.
- [Tests or fixtures still seed the retired keys] → Fixtures are updated in the
  same change and the fail-closed path is covered by a dedicated test.
- [A future adapter wants a single-command fallback] → Direct dispatch is the
  contract; new adapters provide all three stage invokes or fail closed.

## Migration Plan

1. Deploy the orchestrator, compiler, and adapter-default changes together; a
   partially updated install would still resolve the legacy `invoke` default.
2. Operator manifests using `invoke`/`max_attempts` are updated to the three
   stage invokes; the fail-closed error names the required keys when missed.
3. Rollback is a revert of the code and spec change; previously valid legacy
   manifests resume working only if the legacy path is restored.
