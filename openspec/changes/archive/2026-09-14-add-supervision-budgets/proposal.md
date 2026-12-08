# Proposal: add-supervision-budgets

## Why

Supervised plan execution must bound what a job spends — but today's budget
surface is run-scoped and fragile: the `--budget-minutes` / `--budget-usd`
gates recompute spend from worktree telemetry (`compute_run_spend`), exclude
unresolved cost from the numeric total, and lose all accounting across
`opsx-plan reset`, so identical failure loops can restart with a fresh slate.
The archived `define-supervision-ledger-contract` established the protected
job policy with opaque `budgets` and `deadlines` fields but deliberately
deferred their content. This change gives those fields a versioned schema and
a durable reserve-before-dispatch enforcement model, so every supervised
model call is accounted, unknown cost is never treated as free, and budgets
survive reset.

## What Changes

- Define the versioned budgets/deadlines payload in the protected job policy
  under one `BUDGET_SCHEMA_VERSION = 1`: total and per-action cost (USD) and
  elapsed limits covering every supervised call the plan orchestrator
  dispatches — `implementer` / `reviewer` / `archiver` workers, the
  `supervised_author` create stage, `acceptance_reviewer` / `fixer` /
  `verifier` auxiliaries, retries, and `implementer_escalation`. The
  allowlist-exempt supervisor remains budget-counted; the frontier primary
  session's own usage is wired to this boundary by the session-bridge change.
- Add a durable reservation ledger in the supervisor store: reserve an
  estimated cost (pricing catalog × provider token caps × stated headroom)
  before dispatch, reconcile observed usage after, and never double-bill
  duplicate results for one action. Unknown or interrupted reservations are
  retained rather than released, consuming the `reservation_state` vocabulary
  from `register-supervised-model-roles`; a dispatch whose usage cannot be
  priced blocks with a named error instead of running unaccounted.
- Persist per-incident attempt signatures durably so identical incidents
  cannot loop without bound across `opsx-plan reset`; budget and attempt
  accounting lives in the external supervisor ledger, not the worktree JSON
  state that reset rewrites.
- Separate execution deadlines from human waits: only active execution
  consumes the execution deadline; an expected human wait is durable state
  that consumes nothing.
- Enforce hard USD limits honestly: reservations include provider token-cap
  headroom, and the contract states that enforcement bounds overshoot rather
  than pretending to impose an exact real-time ceiling. Budget increases
  happen only through an explicit operator policy revision; no worker path
  and no plan reset can raise or clear them.
- Apply bounded transient backoff to retryable budget-gate failures and
  surface genuine human blockers (such as an exhausted budget needing an
  operator increase) as actionable state instead of retrying forever.
- Add an additive `role` dimension to telemetry records while preserving the
  legacy schema for existing readers; collect the core metrics as an explicit
  step before report/dashboard aggregation; keep supervisor-family role usage
  out of the legacy per-change model leaderboard by filtering the aggregation
  input, leaving the grouping logic — and the unrelated in-flight
  leaderboard-attribution change — untouched.

Out of scope (unchanged by this change): deciding incident repair
(`add-bounded-incident-recovery`), the session bridge, reporting UI, changing
legacy telemetry fields, the mixed-model leaderboard attribution fix, and the
broker/journal/lifecycle command surfaces that will call these budget
primitives.

## Capabilities

### New Capabilities

(None.)

### Modified Capabilities

- `durable-plan-supervision`: defines the versioned budgets/deadlines policy
  payload, the reservation-before-dispatch and reconciliation model with no
  double billing, retention of unknown/interrupted reservations,
  unknown-pricing blocking, reset-surviving budget and incident-attempt
  accounting, execution-deadline versus human-wait separation, operator-only
  budget increases, honest hard-limit headroom, and bounded backoff with
  actionable human blockers.
- `plan-run-observability`: adds the additive telemetry `role` dimension with
  the legacy schema preserved, the explicit core-metrics collection step
  before report aggregation, and the supervisor-role exclusion from the
  legacy per-change model leaderboard projection.
- `adapter-model-configuration`: binds supervised budget pricing to each
  role's exact pinned model identity through the existing resolution
  precedence — the allowlist-exempt `supervisor` is still priced and
  budget-counted, and no cross-role identity fallback is permitted for
  pricing.

## Impact

- **Code:** a new stdlib-only `lib/supervisor/budgets.py` (versioned payload
  schema, reservation engine, attempt-signature accounting, deadline
  accounting, pure budget decisions); `lib/supervisor/ledger.py` (a
  forward-only migration adding reservation and incident-attempt tables,
  chained on whatever schema head exists at merge time — coordinated with the
  in-flight `add-process-singleton-lock` v2 fencing migration);
  `orchestrator/opsx-plan.py` (supervised budget gates in the existing run
  paths, alongside the unchanged legacy flags);
  `lib/orchestrator/telemetry.py` (additive `role` field);
  `lib/metrics/aggregator.py` (core-metrics collection entry and leaderboard
  input filtering only — no grouping or attribution changes).
- **Docs:** `core/plan-supervision.md` gains the budget contract: payload
  schema, reservation model, headroom honesty, reset survival, deadline
  semantics, and operator-only increases.
- **Tests:** new `tests/supervisor/test_supervision_budgets.py`; aggregator
  and telemetry tests for the role dimension, core-metrics collection, and
  the leaderboard exclusion.
- **Dependencies:** builds on the archived `define-supervision-ledger-contract`;
  consumes the dispatch identity record and `reservation_state` vocabulary
  from the in-flight `register-supervised-model-roles`; coordinates ledger
  schema-head ordering with the in-flight `add-process-singleton-lock`;
  explicitly does not touch the in-flight
  `fix-mixed-model-leaderboard-attribution`. No new runtime dependencies;
  stdlib only.
- **Compatibility:** no breaking changes. Legacy unregistered runs and the
  `--budget-minutes` / `--budget-usd` flags behave exactly as before; the
  durable budget layer applies to supervised jobs. Real inexpensive-model
  qualification remains an operator `(manual)` follow-up, never an unmarked
  blocking task of this change.
