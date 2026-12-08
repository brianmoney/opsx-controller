# Design: add-supervision-budgets

## Context

See `proposal.md` — Why for motivation. The current state that shapes this
design:

- `lib/supervisor/ledger.py` (schema v1) stores jobs, actions, dispatches,
  incidents, evidence, and the insert-only `job_policies` record. The policy
  carries opaque `budgets` and `deadlines` TEXT columns listed in
  `REQUIRED_POLICY_FIELDS` with no defined content. The package is
  stdlib-only and, by its documented module discipline, never imports
  `lib.orchestrator`, `lib.metrics`, `lib.pricing`, or `lib.models`.
- The in-flight `add-process-singleton-lock` change adds `_migrate_1_to_2`
  (a `fencing_records` table) and bumps `CURRENT_SCHEMA_VERSION` to 2.
- The in-flight `register-supervised-model-roles` change adds
  `lib/supervisor/model_policy.py` with the dispatch identity record
  (`observation_state` ∈ requested/observed/unknown/interrupted,
  `reservation_state` ∈ reserved/retained/reconciled) and classifies
  `supervisor` as allowlist-exempt but budget-counted, explicitly leaving
  the counting to this change.
- Legacy budget gates live in `orchestrator/opsx-plan.py`:
  `run_direct_change(..., budget_deadline, budget_usd)` checks a deadline
  and `compute_run_spend()` (telemetry JSONL, sums only `status ==
  "estimated"` costs) per run. Pricing comes from
  `lib/pricing/catalog.toml` via `PricingCatalog.resolve()` returning
  `ResolvedPrice` or `UnresolvedPrice(reason)`, consumed by
  `lib/orchestrator/cost.py::estimate_stage_cost`.
- Telemetry (`lib/orchestrator/telemetry.py`,
  `TELEMETRY_SCHEMA_VERSION = 1`) has no role dimension; `_STAGE_ROLE` maps
  only implement/review/archive. The legacy model leaderboard is built in
  `lib/metrics/aggregator.py::_build_leaderboard`, which the unrelated
  in-flight `fix-mixed-model-leaderboard-attribution` change edits.

## Goals / Non-Goals

**Goals:**

- A stdlib-only `lib/supervisor/budgets.py` defining the versioned
  budgets/deadlines payload schema (`BUDGET_SCHEMA_VERSION = 1`), the
  reservation/reconciliation model, incident attempt signatures, deadline
  accounting, and the pure budget decisions and named errors.
- Durable ledger tables for reservations and incident attempts, added by a
  forward-only migration chained on the schema head that exists at merge
  time.
- Supervised budget gates wired into the existing run paths at the same
  checkpoints the legacy `--budget-minutes` / `--budget-usd` gates occupy,
  active only for registered supervised jobs; legacy runs untouched.
- Telemetry `role` dimension (additive, schema-compatible), explicit
  core-metrics collection before report aggregation, and supervisor-family
  exclusion from the leaderboard input stream.

**Non-Goals:**

- Dispatch journalling, the broker, the session bridge, and lifecycle
  commands — later changes consume these primitives (`add-action-journal-dispatch`
  wires reserve/reconcile into the journal; the bridge feeds real primary
  usage). In particular, the frontier `supervisor` primary session's
  invocation — and therefore its accounting — is owned by the session-bridge
  change, which routes primary usage through this change's reserve/reconcile
  boundary; this change does not fabricate a primary call site.
- Incident repair policy: this change records signatures and enforces the
  bound; choosing remedies is `add-bounded-incident-recovery`.
- Changing the leaderboard grouping/attribution logic or any legacy
  telemetry field semantics.
- Live model availability probing; pricing remains catalog-based.

## Decisions

### D1. Budget state lives in two new ledger tables, added by a head-chained additive migration

New tables:

- `reservations(id, job_id FK, action_id FK, role, requested_model,
  reserved_cost_usd, reserved_elapsed_minutes, state
  CHECK(state IN ('reserved','retained','reconciled')),
  observed_input_tokens, observed_output_tokens, observed_cached_tokens,
  observed_reasoning_tokens, observed_cost_usd, observed_elapsed_minutes,
  pricing_catalog_version, created_at, reconciled_at)`
- `incident_attempts(job_id FK, signature, attempt_count, first_seen_at,
  last_seen_at, PRIMARY KEY (job_id, signature))`

Job consumption is derived: `SUM` over the job's reservations of reconciled
observed cost plus retained/reserved estimates. Alternatives considered:
(a) folding reservation columns into `actions` — rejected, because an action
can be re-dispatched (retries) and each dispatch attempt needs its own
reservation row with a state machine, while `actions` models the logical
unit of work; (b) storing reservations as `evidence` payloads — rejected,
because evidence is append-only and reservations need indexed state
transitions and aggregate queries.

**Schema-head coordination:** the migration is strictly additive and chained
on whatever `CURRENT_SCHEMA_VERSION` head exists when the change lands —
`_migrate_2_to_3` if `add-process-singleton-lock` has merged, otherwise
`_migrate_1_to_2` and the lock change retargets. The two changes must not
both claim the same target version; whichever merges second rebases its
migration. The spec deltas deliberately name no version number.

### D2. Pricing is injected across the `lib/supervisor` package boundary

The supervisor package's documented discipline forbids importing
`lib.pricing` / `lib.orchestrator`. Reservation estimation therefore happens
at the orchestrator boundary: the gate code resolves the pinned identity,
consults the pricing catalog and token-cap envelope, and passes a computed
estimate into `budgets.reserve(...)` as plain data. `budgets.py` owns the
named errors (`BudgetError` family: `BudgetVersionError`,
`BudgetShapeError`, `UnknownPricingError`, `BudgetExhaustedError`,
`BoundedAttemptsExceededError`) and the pure decisions (payload
validate/encode/decode, exhaustion predicates, retention classification,
backoff schedule); it never performs I/O beyond the ledger handle it is
given. This mirrors how `model_policy.py` stays pure while the ledger routes
through it.

Unknown pricing is detected at the boundary from `UnresolvedPrice` /
`status != "estimated"` and raised as `UnknownPricingError` before any
dispatch side effect.

### D3. Reservation estimate = catalog rate × token-cap envelope × headroom

The estimate for a dispatch is `rate(pinned model) × envelope × headroom`,
where the envelope is the per-call token cap (provider caps for the pinned
model where known, else a conservative default) and the headroom is a
documented multiplier. Both ship as module-level constants
(`DEFAULT_TOKEN_CAP_ENVELOPE`, `HEADROOM_MULTIPLIER`) in v1 and are recorded
per-reservation via `pricing_catalog_version` and the reserved amounts, so
every estimate is auditable. Putting them in the policy payload was
considered and deferred: the payload has a version bump path if operators
later need per-job envelopes, and v1 keeps registration simple. The contract
documentation states the bounded-overshoot semantics (spec: hard-limit
headroom requirement).

### D4. Elapsed accounting excludes waits by construction, not subtraction after the fact

Execution elapsed is accumulated from ledger dispatch intervals
(`dispatches.dispatched_at` → completion) plus active run intervals. A human
wait is a durable job state transition (`jobs.state` → human-wait with an
entered timestamp); while in that state no execution interval accrues, and
on resume the accumulated total continues from its pre-wait value. The
deadline check evaluates `execution_elapsed ≥ execution_deadline_minutes`
using only execution intervals, so an expected wait can never consume the
deadline — there is no separate "wait budget" to subtract. This matches the
lock change's model (a human-waiting job retains ownership while holding no
execution lock).

### D5. Reset survival is a storage-location guarantee, not a hook

All budget and attempt state lives in the external supervisor ledger;
`opsx-plan reset` rewrites only worktree JSON. This change adds no reset
hook: survival follows from the trusted-location contract. A test asserts
consumption and attempt counts are byte-identical across a reset.

### D6. Incident attempt signature is a stable content hash

`signature = sha256(kind | change_id | stage | failure discriminator)` —
enough to identify "the same incident" without embedding volatile detail
(timestamps, round numbers). `record_incident_attempt` increments
`(job_id, signature)` and returns the count; the gate refuses when the count
reaches the policy's `max_incident_attempts` with
`BoundedAttemptsExceededError`. Recovery choosing what to do about an
incident is out of scope.

### D7. Telemetry gains an optional `role`; collection and exclusion sit at the aggregation boundary

`build_telemetry_record` accepts an optional role and emits it top-level;
`TELEMETRY_SCHEMA_VERSION` stays 1 because the field is additive and
optional (existing readers ignore unknown keys; absence means legacy
interpretation). The stage→role coverage extends to create
(`supervised_author` under supervision), acceptance/fix/verify, and
escalation, while unmapped legacy stages simply omit the field.

A new `lib/metrics` core-metrics collection function assembles per-role
tokens/cost/duration and job totals from telemetry plus ledger reservations;
`aggregate()` calls it first and report/dashboard consume its output.
Supervisor-family roles (`supervisor`, `supervised_author`,
`acceptance_reviewer`, `fixer`, `verifier`) are filtered out of the record
stream handed to `_build_leaderboard` — a call-site filter in `aggregate()`,
not an edit to `_build_leaderboard` itself, so the in-flight attribution
change keeps full ownership of the grouping logic.

### D8. Backoff is bounded and human blockers are terminal states

Transient gate failures (ledger write contention, retryable catalog load
failure) retry on an exponential schedule (base 0.5 s, cap 8 s, max 3
attempts — module constants), each retry recorded; exhaustion of the
schedule yields a blocked state naming the reason. Genuine human blockers
(budget exhausted, bounded attempts reached, legacy-unversioned policy) are
terminal actionable states naming the required operator action; nothing
retries or self-repairs them.

### D9. Supervised gates slot into the existing run-loop checkpoints

For a worktree with a registered supervised job, the run path reserves
before each stage dispatch and reconciles from the telemetry record after
each dispatch, replacing the legacy `compute_run_spend` gate for that job;
the legacy flags keep their exact behavior for unregistered runs. Full
journal integration (reserve at intent, reconcile at evidence) is the
dispatch change's job; this change's gates are the enforcement primitives
plus their first wired call sites. The `supervisor` primary session is not a
run-loop stage, so its usage is not accounted by this change; the
session-bridge change wires the frontier primary's invocation to the same
reserve/reconcile boundary.

**Review scope:** no production supervisor-primary call site is in scope for
this change. The supervisor role's pricing and reservation behavior is a
boundary primitive defined and tested here; requiring a wired primary dispatch
contradicts this decision and the plan document's out-of-scope statement.

## Risks / Trade-offs

- [Two in-flight changes extend `ledger.py` and bump the schema version] →
  Strictly additive migrations plus the rebase rule in D1; a merge-time test
  asserts the migration chain applies cleanly from v1 to head.
- [`register-supervised-model-roles` may not have merged when this lands] →
  `budgets.py` mirrors its `observation_state` / `reservation_state` string
  values exactly and treats the identity record as a data shape; whichever
  change lands second reconciles to the shared definitions. The plan's
  sequence lands roles first, and this change's tests pin the vocabulary.
- [Headroom over-reservation can block dispatch earlier than "true" cost
  would] → Accepted: conservative by design, documented in the contract, and
  bounded by per-action limits the operator sets with headroom in mind.
- [The frontier primary's real usage stream does not exist until the session
  bridge lands] → The accounting surface is complete and tested with
  synthetic evidence; the bridge change feeds live primary usage into the
  same reservation/reconciliation path. No design rework expected.
- [Retained reservations can pin a job at its limit forever when usage is
  unknowable] → Intentional fail-closed; the escape hatch is the existing
  operator policy revision, never an automatic release.
- [Telemetry `role` on records consumed by older installed runtimes] → The
  field is additive and ignored by existing readers; mixed-version
  report/dashboard output keeps legacy behavior for role-less records.

## Migration Plan

1. Land `lib/supervisor/budgets.py` and the additive ledger migration; the
   installer already copies the whole `lib/supervisor` package, so deployed
   runtimes pick it up on reinstall (maintainer step, per repo guidance).
2. Wire telemetry `role` emission and the core-metrics collection; both are
   additive and safe to deploy before any supervised job exists.
3. Enable the supervised gates; they activate only for worktrees with a
   registered supervised job, so there is no cutover for legacy runs.
4. Rollback: none for the ledger (forward-only migrations); code rollback is
   safe because unused tables are inert and legacy runs never touch them.

## Open Questions

- Concrete per-provider token-cap envelope values: v1 ships conservative
  defaults as documented constants; tuning them changes no spec, schema, or
  task.
- Whether acceptance/fix/verify stages reuse the existing telemetry writer
  or emit through the journal: decided by the lifecycle/dispatch changes;
  this change's primitives are stage-agnostic either way.
