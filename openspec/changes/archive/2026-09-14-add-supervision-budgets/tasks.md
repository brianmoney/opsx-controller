# Tasks: add-supervision-budgets

## 1. Budget policy module

- [x] 1.1 Create `lib/supervisor/budgets.py` (stdlib-only, honoring the
  package discipline in `lib/supervisor/__init__.py`: no imports of
  `lib.orchestrator`, `lib.metrics`, `lib.pricing`, or `lib.models`) with
  `BUDGET_SCHEMA_VERSION = 1` and the `BudgetError` family:
  `BudgetVersionError`, `BudgetShapeError`, `UnknownPricingError`,
  `BudgetExhaustedError`, `BoundedAttemptsExceededError`
- [x] 1.2 Implement `validate_budgets(payload)` / `validate_deadlines(payload)`
  enforcing the spec shapes (`version` plus the four null-able limits and
  `max_incident_attempts`; `execution_deadline_minutes` for deadlines),
  rejecting non-object/wrong-shape values with `BudgetShapeError`, newer
  versions with `BudgetVersionError`, and an all-null `budgets` payload with
  `BudgetShapeError`
- [x] 1.3 Implement `encode_budgets` / `decode_budgets` (and the
  `deadlines` pair) with the `legacy_unversioned` classification for
  pre-schema JSON values lacking `version`, exposed alongside
  `model_policy_state` as a `budget_policy_state` mapping with `versioned` /
  `legacy_unversioned` values; a consumer of a legacy payload fails closed
  for supervised dispatch
- [x] 1.4 Define module constants `DEFAULT_TOKEN_CAP_ENVELOPE`,
  `HEADROOM_MULTIPLIER`, and the backoff schedule (base 0.5 s, cap 8 s,
  max 3 attempts), each documented as the v1 conservative defaults
- [x] 1.5 Mirror the `observation_state` / `reservation_state` string values
  from `register-supervised-model-roles` (`unknown`, `interrupted` →
  retained) and implement the pure retention classification and exhaustion
  predicates over reservation records

## 2. Ledger migration and storage

- [x] 2.1 Add a strictly additive forward-only migration in
  `lib/supervisor/ledger.py`, chained on the current `CURRENT_SCHEMA_VERSION`
  head at merge time (`_migrate_2_to_3` if `add-process-singleton-lock` has
  landed, else `_migrate_1_to_2` and coordinate retargeting), creating the
  `reservations` and `incident_attempts` tables from design D1
- [x] 2.2 Add ledger methods `insert_reservation`, `reconcile_reservation`,
  `retain_reservation`, `reservations_for_job`, `record_incident_attempt`
  (increment-and-return-count on `(job_id, signature)`), and
  `budget_policy_state` decoding routed through `lib/supervisor/budgets.py`,
  all inside the existing `_transaction()` discipline
- [x] 2.3 Derive job consumption (reconciled observed amounts plus
  reserved/retained estimates) with a `consumption_for_job(job_id)` query
  helper
- [x] 2.4 Add a migration-chain test asserting a v1 ledger migrates cleanly
  to head with existing rows preserved

## 3. Reservation engine and gate wiring

- [x] 3.1 Implement `budgets.reserve(...)`: given job id, action identity,
  role, pinned model, and a boundary-computed estimate, enforce the
  per-action and total limits (raising `BudgetExhaustedError` with the
  exhausted limit named), then durably insert the reservation before return
- [x] 3.2 Implement `budgets.reconcile(...)`: write observed usage against
  the action's reservation, deduplicating repeat deliveries so a duplicate
  result never double-bills, and implement retention on `unknown` /
  `interrupted` observation states
- [x] 3.3 In `orchestrator/opsx-plan.py`, for worktrees with a registered
  supervised job only, compute the reservation estimate at the dispatch
  boundary from `lib/pricing` (pinned identity via the job policy's
  `model_selection`, catalog rate × token-cap envelope × headroom), raising
  `UnknownPricingError` on `UnresolvedPrice` or unavailable identity before
  any side effect
- [x] 3.4 Wire reserve-before-dispatch and reconcile-after-dispatch into the
  existing run paths (`invoke_direct_stage` / create dispatch call sites)
  for supervised jobs, leaving the legacy `--budget-minutes` /
  `--budget-usd` gates and `compute_run_spend` behavior byte-identical for
  unregistered runs
- [x] 3.5 Cover create-stage, retry, and `implementer_escalation` dispatches
  so each supervised call class is reserved and reconciled as its own
  action

> Scope note: the frontier `supervisor` primary session is not a dispatch path
> this change owns. Its invocation and accounting are wired by
> `add-opencode-session-bridge` through this change's reserve/reconcile
> boundary; this change defines and tests the supervisor-role pricing and
> reservation primitives but adds no production supervisor-primary call site.

## 4. Deadline and human-wait accounting

- [x] 4.1 Implement execution-elapsed accumulation from ledger dispatch and
  active-run intervals, with human-wait job-state intervals excluded by
  construction (design D4)
- [x] 4.2 Enforce `execution_deadline_minutes` against execution elapsed
  only, and record a human wait as durable job state consuming no deadline
  or elapsed budget; on resume, continue accounting from the pre-wait total

## 5. Incident attempt signatures

- [x] 5.1 Implement the stable signature hash (design D6) and
  `record_incident_attempt` enforcement: refuse further identical attempts
  at the policy's `max_incident_attempts` with `BoundedAttemptsExceededError`
- [x] 5.2 Assert signatures, counts, consumption, and reservations persist
  byte-identical across `opsx-plan reset`

## 6. Backoff and blocked states

- [x] 6.1 Implement bounded transient backoff for budget-gate failures
  (ledger write contention, retryable catalog load failure) per the D8
  schedule, recording each retry in the ledger
- [x] 6.2 Surface terminal human blockers (exhausted budget, bounded
  attempts, legacy-unversioned policy) as actionable blocked states naming
  the required operator action, with no automatic retry or self-increase
- [x] 6.3 Enforce operator-only budget changes: budget/deadline values mutate
  only via the ledger's explicit `revise_policy` revision path; assert reset,
  exhaustion handling, and worker paths cannot raise, clear, or re-baseline
  a limit, and that an increase applies only to subsequent reservations

## 7. Telemetry role dimension

- [x] 7.1 Add an optional top-level `role` field to
  `build_telemetry_record()` in `lib/orchestrator/telemetry.py`, keeping
  `TELEMETRY_SCHEMA_VERSION = 1` and every legacy field unchanged
- [x] 7.2 Populate `role` for supervised dispatches (create via
  `supervised_author`, implement/review/archive, retries, escalation, and
  auxiliary roles), leaving unmapped legacy stages with the field absent
- [x] 7.3 Assert legacy records without `role` still parse and existing
  consumers' behavior is unchanged on records that carry it

## 8. Core metrics and leaderboard exclusion

- [x] 8.1 Add a read-only core-metrics collection function in `lib/metrics`
  assembling per-role tokens, cost, and duration plus job-level totals from
  telemetry and ledger reservations
- [x] 8.2 Call the collection step at the start of
  `lib/metrics/aggregator.py::aggregate()` so report and dashboard consume
  collected core metrics
- [x] 8.3 Filter supervisor-family roles (`supervisor`, `supervised_author`,
  `acceptance_reviewer`, `fixer`, `verifier`) out of the record stream
  handed to `_build_leaderboard` at the `aggregate()` call site only — no
  edits to `_build_leaderboard` or the grouping/attribution logic owned by
  `fix-mixed-model-leaderboard-attribution`
- [x] 8.4 Assert supervisor-family usage still appears in per-role telemetry
  views and core metrics, and that role-less changes produce leaderboard
  entries identical to the pre-change computation

## 9. Documentation

- [x] 9.1 Extend `core/plan-supervision.md` with the budget contract: the
  versioned payload shapes, the reservation/reconciliation model with
  retention, the headroom and bounded-overshoot statement for hard limits
  (no exact real-time ceiling claim), reset survival, deadline/wait
  separation, operator-only increases, and bounded backoff

## 10. Tests

- [x] 10.1 Create `tests/supervisor/test_supervision_budgets.py` asserting:
  reservation durable before dispatch (and dispatch blocked when the
  reservation write fails); reconciliation without double billing;
  deduplication of duplicate results; retention of unknown and interrupted
  reservations; unknown pricing blocking with a named error; per-action and
  total limit enforcement; consumption and attempt-signature survival across
  `opsx-plan reset`; bounded identical-incident refusal; human-wait duration
  excluded from the execution deadline and from elapsed budgets;
  operator-only increases (worker/reset paths refused, increases apply only
  forward); bounded backoff with recorded retries and terminal blocked
  states; supervisor role budget-counted; legacy unregistered runs untouched
- [x] 10.2 Add telemetry tests for the additive `role` field (task group 7
  cases) and aggregator tests for core-metrics collection before report and
  the leaderboard input exclusion (task group 8 cases)

## 11. Validation

- [x] 11.1 Run `python3 -m unittest discover -t . -s tests` from the
  repository root
- [x] 11.2 Run `node tests/opencode/test-opsx-usage-emitter.js` (telemetry
  surface changed)
- [x] 11.3 Run `openspec validate add-supervision-budgets --strict`

## 12. Manual follow-up

- [x] 12.1 Operator qualification of real inexpensive-model pricing coverage in `lib/pricing/catalog.toml` for the roles their supervised jobs pin (manual)
