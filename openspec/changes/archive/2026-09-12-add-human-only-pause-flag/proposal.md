# Proposal: add-human-only-pause-flag

## Why

The durable-plan-supervision plan introduces supervised jobs whose
policy-bound authority may release `pause_before` gates, but the manifest
today cannot express whether a gate requires a human operator or may be
delegated. The plan defines `pause_before_human_only` semantics (legacy
`pause_before = true` defaults to human-only; an explicit `false` delegates;
`true` without `pause_before = true` is invalid), and the archived
`define-supervision-ledger-contract` change deliberately deferred every
manifest key. Because the loader silently drops unknown keys today, nothing
can even round-trip the flag. This change adds the key and its validation
semantics across every canonical manifest surface so the later broker and
lifecycle changes have a fixed, validated contract to enforce.

## What Changes

- Add `pause_before_human_only` as an optional per-change `[[changes]]`
  manifest key in the plan loader, with strict boolean validation: a
  non-boolean value is rejected with a named error, and `true` without
  `pause_before = true` is rejected with a named error.
- Resolve the flag in loaded manifest data: absent with `pause_before = true`
  resolves to human-only (the legacy default); an explicit `false` delegates
  approval to the supervised job's policy-bound authority. Manifests that
  never set the key load exactly as before.
- Preserve the resolved semantics through derived single-change manifest
  generation (serialization and round-trip comparison).
- Document the key in the compiler schema guidance and the compile prompt's
  manual-gate rule so compiled manifests can express it.
- Exercise the key in the canonical sample markdown/TOML pair.
- Document the key in `core/plan-authoring.md` (and its codex-cli plugin
  mirror), the manifest skill schema reference (and its codex-cli plugin
  mirror), and the operator-facing workflow documentation.
- Add `tests/supervisor/test_pause_flag.py` covering the three resolution
  cases, the named invalid-combination error, non-boolean rejection, and
  unchanged legacy loading; extend sample, compiler, and derived-manifest
  tests to cover the key.

Out of scope (unchanged by this change): runtime enforcement of the flag —
the broker and lifecycle changes enforce it; the `opsx-plan supervise`
surface; supervised model-role resolution; and any behavior change for
manifests that never set the new key.

## Capabilities

### New Capabilities

(None.)

### Modified Capabilities

- `durable-plan-supervision`: adds the approval-authority semantics the flag
  selects between — human-only operator approval by default, delegation to
  the supervised job's policy-bound authority only by explicit opt-out, and
  the invalidity of human-only without a gate.
- `plan-manifest-lifecycle`: adds the loader contract for the key — strict
  boolean validation, named errors, resolution into loaded manifest data,
  unchanged legacy loading, and preservation through derived-manifest
  round-trips.
- `adapter-aware-plan-compilation`: adds the requirement that compiler
  schema guidance and the compile prompt document the key and its
  valid-combination rule so compilation preserves it.
- `plan-operator-cli`: adds the requirement that operator-facing
  documentation describes the key, its human-only default, the delegation
  opt-out, and the invalid combination.

## Impact

- **Code:** `lib/orchestrator/planref.py` (loader parse/validate/resolve),
  `lib/orchestrator/compiler.py` (schema guidance, compile prompt),
  `orchestrator/opsx-plan.py` (derived-manifest synthesis, serialization,
  and round-trip comparison keys).
- **Samples:** `orchestrator/samples/sample-plan.md`,
  `orchestrator/samples/sample-plan.toml`.
- **Docs/schema references:** `core/plan-authoring.md`,
  `adapters/codex-cli/plugin/opsx-controller/plan-authoring.md` (mirror),
  `skills/opsx-plan-manifest/references/schema.md`,
  `adapters/codex-cli/plugin/skills/opsx-plan-manifest/references/schema.md`
  (mirror), `docs/opsx-plan-operator-workflow.md`, `orchestrator/README.md`.
- **Tests:** new `tests/supervisor/test_pause_flag.py`; extensions to
  compiler/sample and derived-manifest tests.
- **Dependencies:** builds on the accepted supervision contract from
  `define-supervision-ledger-contract` (archived 2026-09-12). No new runtime
  dependencies; stdlib only.
- **Compatibility:** no breaking changes. Manifests without the key load
  and run exactly as before; runtime enforcement arrives with
  `enforce-broker-mediated-approvals`.
