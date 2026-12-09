# Design: add-supervision-observability

## Context

See `proposal.md` — Why for motivation. The current state that shapes this
design:

- `opsx-plan supervise inspect` already builds a read-only projection of a
  registered job in `lib/orchestrator/cmd_supervise.py`
  (`_inspect_projection`, `cmd_supervise_inspect` with `--json`): `job_id`,
  `run_id`, `state`, `repo_root`, `worktree`, `owner`, timestamps,
  `policy{revision, policy_version, manifest_snapshot_hash,
  budget_policy_state}`, `budget_posture{budgets, deadlines, consumption}`,
  `waits[]`, `recent_actions[]`, `recent_incidents[]`, `linkage_config`,
  `pending_manual_tasks`. It reads the ledger through
  `lib/orchestrator/supervision.py` helpers (`ledger_path`,
  `open_registration`) and `lib/supervisor/ledger.py` read APIs and requires
  neither the lock nor a live service.
- `opsx-plan status` (`lib/orchestrator/cmd_status.py`) and `opsx-plan report`
  (`lib/orchestrator/report.py`) read plan state plus telemetry only; neither
  knows the supervisor ledger. `status` is human-text only (no `--json`);
  `report` has `--json` with keys `command`, `plan_name`, `run_id`, `filters`,
  `plan_metrics`, `change_metrics`, `stage_aggregates`, `core_metrics`,
  `model_leaderboard`, `warnings`. `report` already carries budget figures in
  `core_metrics`, and supervisor-family usage is already excluded from the
  leaderboard at the aggregation input
  (`lib/metrics/aggregator.py::filter_leaderboard_records`,
  `SUPERVISOR_FAMILY_ROLES`).
- `opsx-plan dashboard` (`lib/orchestrator/dashboard.py`) renders a fixed set
  of HTML sections from the same aggregation; it has no JSON mode.
- Steering today is a `receipts` row of kind `pause`/`steer` written by
  `lib/supervisor/broker.py::record_pause_or_steer`, surfaced to workers as
  `{receipt_id, change_id, kind, authority}` from
  `lib/supervisor/endpoints.py::_worker_request_action`. Receipts have
  `id, job_id, change_id, kind, checkpoint, material_hash, authority,
  actor_principal, detail, created_at` — no request identity, no
  acknowledgement, and no durable notification offset. `ReceiptWakeTracker`
  keeps its high-water cursor in memory and resets to 0 on restart, so a
  notification consumer is at-least-once, not reboot-deduplicated.
- `lib/supervisor/ledger.py` is at `CURRENT_SCHEMA_VERSION = 8` with
  forward-only migrations and an insert-only `job_policies` trigger. The
  package must not import `lib.orchestrator`, `lib.metrics`, `lib.pricing`, or
  `lib.models`; the orchestrator side may import the package.
- `core/plan-supervision.md` already fixes record identity and `run_id`
  linkage, the human wait, stop boundaries, incidents, and the protected
  policy; this change adds the projection and steering contract on top.

## Goals / Non-Goals

**Goals:**

- One read-only supervision projection with a single field model, reused by
  `supervise inspect`, `status`, `report`, and the dashboard.
- Durable steering request identity, safe-boundary acknowledgement, and
  reboot-deduplicated notifications that are independent of gate durability.
- Supervisor state visible to operators in the surfaces they already use,
  without changing unregistered-plan output.
- A cost-per-correct-completion definition with named inputs and limitations.

**Non-Goals:**

- Changing `supervise inspect`'s existing fields or its `--json` contract;
  the projection is a superset and its existing keys keep their names.
- Changing leaderboard grouping/attribution, the existing leaderboard
  exclusion, or any legacy telemetry field.
- New model roles, new runtime dependencies, or any behavior change for
  unregistered plans.
- Replacing the existing review gate or acceptance stage.

## Decisions

### D1. The projection is a read-only orchestrator-side collector built on the existing inspect field model

Extract the read-only job projection out of the `cmd_supervise` CLI handler
into `lib/orchestrator/supervision.py` as a reusable function (for example
`project_job(repo_root, plan, *, job_id=None, ledger=None)`), and have
`cmd_supervise_inspect` call it so `supervise inspect` keeps its current
output. The observability surfaces build on the same function rather than
re-deriving fields, guaranteeing one field model.

The collector opens the ledger read-only (`create=False`, a read connection
with a busy timeout), reads only ledger and existing plan state, and never
calls the mutating projection path (`project_broker_state`,
`persist_projection`, `save_state`) or acquires the execution lock. It is
empty when no job is registered. This keeps the spec's read-only guarantee
structurally true rather than convention-based.

### D2. A forward-only ledger migration adds steering identity, acknowledgement, and a durable notification watermark

Chain a migration on the schema head at merge time (currently v8 → v9):

- `receipts` gains `request_id TEXT`, `ack_state TEXT
  CHECK(ack_state IN ('pending','acknowledged'))`, `ack_boundary TEXT`, and
  `acked_at TEXT`, with a partial unique index on `(job_id, request_id)` so a
  request identity is unique per job. `record_pause_or_steer` generates a
  stable kind-prefixed `request_id` at insert and returns it; the acknowledgement
  is written once, when the service reaches the safe boundary associated with
  the request's kind (for example the change boundary for a pause, the
  terminal or stop boundary for a cancel/drain). Re-acknowledging an already
  acknowledged request is a no-op.
- New table `notification_watermarks(job_id, consumer, high_water,
  updated_at, PRIMARY KEY(job_id, consumer))`. The notification consumer
  seeds its cursor from the recorded high-water on startup, emits only
  receipts above it, and persists the advanced high-water after delivery.
  This makes notification delivery reboot-deduplicated without changing the
  separate `ReceiptWakeTracker` scan, which must keep observing pending
  receipts to wake the job.

Durability of a gate/approval never depends on the notification path: the
receipt (and its acknowledgement) is committed in the broker transaction
before any notification is attempted, and the watermark is an optimization
for delivery, not the record of the gate.

### D3. `report` gains a top-level `supervision` object and the dashboard gains a section; `status` gains a supervised block and `--json`

- `report`: after aggregation, when a registered job exists, add a
  `supervision` key to the `--json` document and print a human
  `Supervision` section. Existing keys, order, and values are untouched, and
  supervisor usage stays out of `model_leaderboard` because the existing
  input filter is reused. Budget figures come from
  `core_metrics`/`budget_posture`, not a second budget computation.
- `dashboard`: append a supervision section to the existing seven-section
  renderer only when a registered job exists, so the no-job HTML is
  byte-identical.
- `status`: `cmd_status_inner` prints a supervised-job block (state, waits,
  policy revision, budget posture, recent incidents) when a job is
  registered, using `repo` already threaded into it. `status` gains an
  additive `--json` flag that emits a structured document containing the plan
  summary and the same supervision object. The `--json` path is a new,
  separate emitter; the existing human path is unchanged.

The supervision object's shape is the D1 projection plus a `metrics` object
carrying the cost-per-correct-completion definition (see D4). It is bounded
to recent actions and incidents so a large ledger does not make `status` or
`report` unbounded.

### D4. Cost-per-correct-completion is a definition with named inputs and no promise

The metric is computed from reconciled supervised cost (`sum_reservations`)
over the count of changes that reached verified completion without a rework
incident (from completion evidence and incident records). The projection
emits `{value, definition, inputs, limitations}` and never a performance,
savings, or quality claim. `limitations` states that the value is only as
complete as reconciled pricing, that retained/unknown usage is excluded from
the numerator by definition, and that it is not a benchmark.

### D5. Supervision identities remain separate and linked

The projection reports `job_id`, `action_id`, `incident_id`, and
`request_id` as their own fields and carries `run_id` as link data, matching
the existing `core/plan-supervision.md` identity contract. No identifier is
redefined, and no supervision identifier is folded into `run_id`.

### D6. Documentation updates the operator surfaces

`core/plan-supervision.md` gains an "Observability and steering" section: the
projection field model, identifier linkage, usage states
(reserved/reconciled/retained), the steering request-identity and
safe-boundary-acknowledgement rules, reboot-deduplicated notifications, and
the metric limitations. `docs/opsx-plan-operator-workflow.md` updates the
Monitoring section for the status/report/dashboard additions.

### D7. Unregistered plans are byte-identical

Every new section is gated on a registered job. The existing status golden
test, report JSON assertions, and dashboard output remain unchanged for plans
with no registered job; new tests assert both the supervised and
unregistered cases.

## Migration

- Ledger: forward-only `v8 → v9`, chained on the head at merge time; old
  ledgers migrate, newer failures use the existing named version error. The
  migration is additive; no existing row is rewritten and no receipt kind
  changes.
- No JSON execution-state schema change and no telemetry schema change.
- No operator action required for unregistered plans.

## Risks / Trade-offs

- **Projection cost on large ledgers.** Mitigated by read-only access,
  recent-N bounds on actions/incidents, and a busy timeout; the projection is
  never on the dispatch critical path.
- **Notification consumer semantics.** A persisted watermark trades
  at-least-once replay for reboot dedup; a crash between delivery and
  watermark persistence can repeat one notification, which is acceptable
  because the notification is advisory and the gate is already durable.
- **Schema-head ordering.** The v9 migration must chain on whatever head
  exists when it lands; the change keeps the migration self-contained and
  version-checked so a rebase only adjusts the from-version.
- **`status --json` is new surface.** It is additive and gated, so legacy
  scripts are unaffected.

## Open Questions

- None blocking. The set of steering verbs surfaced is the existing operator
  verb family (policy revision, pause, drain/stop, resume/retry, cancel);
  "pause-after-change" is expressed as a pause request bound to a change
  checkpoint, so no new verb is required for this change.
