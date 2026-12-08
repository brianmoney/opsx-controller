# Tasks: add-supervision-observability

## 1. Ledger migration: steering identity, acknowledgement, and notification watermark

- [x] 1.1 Add a forward-only migration in `lib/supervisor/ledger.py`, chained
  on the schema head at merge time (currently v8 → v9): `receipts` gains
  `request_id`, `ack_state` (CHECK `pending`/`acknowledged`), `ack_boundary`,
  and `acked_at`, plus a partial unique index on `(job_id, request_id)`; add
  `notification_watermarks(job_id, consumer, high_water, updated_at, PRIMARY
  KEY(job_id, consumer))`. Keep the migration additive: no existing row is
  rewritten and no receipt kind changes; older ledgers migrate and newer
  failures keep the named version error
- [x] 1.2 Add ledger read/write APIs for the new state: persist and read a
  steering request identity and its acknowledgement (idempotent — a second
  acknowledgement of the same request is a no-op), and read/advance a
  notification watermark per job and consumer
- [x] 1.3 Generate a stable kind-prefixed `request_id` when
  `lib/supervisor/broker.py::record_pause_or_steer` records a pause or steer
  receipt and return it to the caller; write the acknowledgement at the safe
  boundary for the request kind, leaving a request acknowledgeable across a
  restart

## 2. Read-only supervision projection

- [x] 2.1 Extract the read-only job projection from
  `lib/orchestrator/cmd_supervise.py` into a reusable function in
  `lib/orchestrator/supervision.py` (job identity and `run_id` linkage, state
  and progress timestamps, policy revision, budget posture, waits, recent
  actions, and recent incidents), and have `cmd_supervise_inspect` call it so
  `supervise inspect` output is unchanged
- [x] 2.2 Extend the projection to include evidence for recent actions,
  observed usage and budget consumption against the protected limits,
  steering requests with `request_id`/`ack_state`/`ack_boundary`, and the
  evidence and human-approval briefing for an open human wait
- [x] 2.3 Guarantee read-only behavior: open the ledger with `create=False`
  and a busy timeout, never call `project_broker_state`,
  `persist_projection`, or `save_state`, never acquire the worktree execution
  lock, and return an empty projection when no job is registered; bound
  actions and incidents to a recent window
- [x] 2.4 Make the steering notification consumer seed its cursor from the
  persisted `notification_watermarks` high-water, emit only receipts above it,
  and persist the advanced watermark after delivery, without changing the
  separate `ReceiptWakeTracker` waking scan

## 3. `opsx-plan status` supervision surface

- [x] 3.1 Add the supervised-job block to `cmd_status_inner` in
  `lib/orchestrator/cmd_status.py` (state and progress, open human and stop
  waits, policy revision, budget posture, recent incidents), gated on a
  registered job so unregistered output is byte-identical
- [x] 3.2 Add an additive `--json` flag to the `status` parser in
  `orchestrator/opsx-plan.py` and a structured emitter that outputs the plan
  summary plus the same `supervision` object, omitting it when no job is
  registered

## 4. `opsx-plan report` and dashboard supervision surfaces

- [x] 4.1 In `lib/orchestrator/report.py`, add a top-level `supervision` key
  to the `--json` document and a human `Supervision` section, built from the
  D1 projection plus the metric definition, reusing the existing
  `core_metrics` budget figures and leaving every existing key, order, and
  value untouched
- [x] 4.2 In `lib/orchestrator/dashboard.py`, append a supervision section to
  the existing section renderer only when a registered job exists, leaving the
  no-job HTML byte-identical; add the renderer in the existing style
- [x] 4.3 Add the cost-per-correct-completion metric definition to the
  projection as `{value, definition, inputs, limitations}` — reconciled
  supervised cost over changes completed without a rework incident — with
  limitations stated and no performance claim
- [x] 4.4 Confirm the legacy model leaderboard projection is untouched:
  supervisor-family usage stays out through the existing
  `filter_leaderboard_records` input filter, and no aggregation grouping or
  attribution logic changes

## 5. Tests

- [x] 5.1 Add `tests/supervisor/test_supervision_report.py` (the `tests/supervisor`
  package already has `__init__.py`) asserting: the projection field model
  (job progress, actions, incidents, evidence, observed usage, waits, budget
  limits, steering acknowledgements); read-only behavior with an unchanged
  ledger and no lock; steering request identity, single safe-boundary
  acknowledgement, and survival across restart; reboot dedup of notifications
  and a notification failure not losing a gate; distinct-but-linked
  supervision identities versus `run_id`; and the cost-per-correct-completion
  definition with no performance claim
- [x] 5.2 Extend the status tests (`tests/orchestrator/test_cmd_status.py`,
  and the golden test) to cover the supervised block, the `--json` supervision
  object, and unchanged unregistered output
- [x] 5.3 Extend `tests/orchestrator/test_report.py` and
  `tests/orchestrator/test_dashboard.py` to cover the new supervision section
  in both output modes and the unchanged no-job output, and add a regression
  assertion that supervisor-family usage is absent from `model_leaderboard`
  while present in the supervision projection

## 6. Documentation and validation

- [x] 6.1 Add the "Observability and steering" contract to
  `core/plan-supervision.md`: the projection field model, identifier linkage,
  reserved/reconciled/retained usage states, steering request identity and
  safe-boundary acknowledgement, reboot-deduplicated notifications, and the
  cost-per-correct-completion limitations
- [x] 6.2 Update the Monitoring section of
  `docs/opsx-plan-operator-workflow.md` for the status/report/dashboard
  supervision surfaces and steering acknowledgements
- [x] 6.3 Run `python3 -m unittest discover -t . -s tests` and
  `node tests/opencode/test-opsx-usage-emitter.js` from the repository root
  and fix failures
- [x] 6.4 Run `openspec validate add-supervision-observability --strict` and
  fix failures
