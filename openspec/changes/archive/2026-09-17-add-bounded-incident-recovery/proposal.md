## Why

A supervised run can already record a durable incident, bound identical
attempts by a stable failure signature, and gate a repair on an independent
verifier verdict — but nothing connects those pieces. When a dispatched action
fails, the engine either replays blindly or stops the job for an operator. The
frontier primary reads the ledger and could choose a targeted remedy, yet no
path routes an incident to the cheap fixer, validates the fixer's diff
independently, and authorizes the resulting commit, reset, or resume from that
evidence. Unattended execution therefore stalls on the failure classes that are
ordinary and recoverable.

## What Changes

- Add a durable incident lifecycle: an incident links to its stable attempt
  signature and moves from `open` through `recovering` to a terminal
  `resolved` or `escalated` state through named, guarded transitions.
- Add a bounded incident-recovery engine covering the known failure classes:
  invalid JSON results after built-in retries are exhausted; transient
  provider 5xx distinguished from permanent auth/billing/config errors; a
  delta `MODIFIED` identity mismatch repaired without altering canonical
  intent; a dirty worktree recovered while preserving all unrelated user work;
  recurring findings; process interruption; and partial archive side effects
  with post-archive fast checks.
- Make recovery explicit rather than blind: the primary chooses a remedy from
  evidence, a cheap fixer applies it, and an independent verifier validates the
  actual diff before any authorized commit, reset, or resume. Recovery effects
  are authorized by an operator-established standing grant; no worker or model
  path can create, widen, or bypass it.
- Route a recurring-findings halt to bounded recovery instead of treating it as
  immediately terminal for a registered supervised job; legacy unregistered
  runs keep their current halt behavior.
- Require a partial archive or failed post-archive fast check to be revalidated
  with a fresh review against canonical manifest and artifact ground truth,
  never accepted on the prior archive's existence.
- Report a root runtime defect in the installed service for operator/repo work
  and refuse to self-edit or self-deploy the service.
- Keep incident signatures and recovery accounting durable across
  `opsx-plan reset` and refuse unbounded identical loops.

## Capabilities

### New Capabilities

None. The recovery engine extends the existing `durable-plan-supervision`
capability rather than introducing a new one.

### Modified Capabilities

- `durable-plan-supervision`: adds the durable incident lifecycle, the
  bounded failure-class recovery model, the primary-chosen/fixer/verifier
  recovery loop, the standing-grant authorization for recovery effects, and
  the root-runtime-defect non-self-repair rule.
- `finding-recurrence-detection`: a change that reaches the recurrence ceiling
  in a registered supervised job routes to bounded incident recovery; the halt
  becomes terminal only when recovery is exhausted or escalated. Unsupervised
  runs keep the existing halt semantics.
- `plan-manifest-lifecycle`: recovery revalidates archive and completion
  material against the same canonical manifest and artifact ground truth as an
  unsupervised run, and a partial archive is never treated as proof of done.

## Impact

- `lib/supervisor/recovery.py` (new module): failure-class classification,
  bounded recovery orchestration, standing-grant evaluation, and fixer/verifier
  routing over the existing `agent_contracts` repair gate.
- `lib/supervisor/ledger.py`: forward-only migration adding incident lifecycle
  state and the incident-to-signature link, plus incident state-transition
  APIs; no change to legacy execution state.
- `lib/supervisor/lifecycle.py` and `lib/supervisor/budgets.py`: recovery plugs
  into existing lifecycle boundaries and incident-attempt accounting.
- `orchestrator/opsx-plan.py`: supervised dispatch failures and the
  `finding_recurrence_exceeded` path consult the recovery engine; legacy
  unregistered runs are unchanged.
- `core/plan-supervision.md`: documents the incident lifecycle and the bounded
  recovery contract.
- Tests: `tests/supervisor/test_incident_recovery.py` (new package-level file)
  plus existing supervisor and orchestrator suites.
