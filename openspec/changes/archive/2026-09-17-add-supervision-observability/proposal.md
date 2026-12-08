# Proposal: add-supervision-observability

## Why

A supervised job is authoritative in the supervisor ledger, but the operator's
everyday monitoring surfaces know nothing about it: `opsx-plan status`,
`opsx-plan report`, and the dashboard read plan state and telemetry only, so
watching a supervised plan means remembering to run the separate
`opsx-plan supervise inspect`. There is no unified view of job progress,
actions, incidents, evidence, observed usage, human waits, and budget
limitations, and the most recent spec-complete pieces —
`add-bounded-incident-recovery` and `add-supervised-plan-lifecycle` — record
state that no operator surface projects.

Operator steering is equally opaque. A pause or steer request is only a
free-text receipt with no request identity and no safe-boundary
acknowledgement, wake-up consumers are at-least-once and reset their cursor on
restart, and there is no durability rule tying a notification to a gate. An
operator cannot tell whether a request was accepted, and a notification
failure risks a lost gate or approval.

## What Changes

- Add a read-only supervision projection over the supervisor ledger: job
  progress, action and incident views, evidence state, observed usage, manual
  waits, budget limitations, and steering state. The projection never mutates
  the JSON execution state or the ledger.
- Extend `opsx-plan status` with a supervised-job block and structured JSON
  output for a registered job; unregistered plans keep their current output.
- Extend `opsx-plan report --json` with a `supervision` section and a
  human-readable supervision section, and add a supervision section to the
  `opsx-plan dashboard` where applicable.
- Give operator steering requests (policy revisions, pause-after-change,
  stop/retry, cancel) a durable request id and a safe-boundary
  acknowledgement, and deduplicate steering notifications across reboot. A
  notification failure SHALL never lose a gate or approval.
- Record the evidence and human-approval briefing in the projection.
- Define cost-per-correct-completion as a metric definition only, with no
  empirical performance promise.
- Keep job and action ids distinct while linking the existing `run_id`
  schema, and keep supervisor-family role usage out of the legacy per-change
  model leaderboard.
- Document the JSON field models and their limitations.

Out of scope: changing reviewer/leaderboard attribution logic, new
model-metrics semantics, and the unrelated in-flight mixed-model leaderboard
attribution change. No new required model roles, no new runtime dependency
(stdlib only), and no behavior change for operators who never register a
supervised job.

## Capabilities

### New Capabilities

(None.)

### Modified Capabilities

- `durable-plan-supervision`: adds the read-only supervision projection
  contract and its field model (job, action, incident, evidence, usage, wait,
  and budget-limit state), durable steering request identity with
  safe-boundary acknowledgement, reboot-deduplicated steering notifications
  that never lose a gate, the evidence and human-approval briefing,
  distinct-but-linked supervision identities, and the cost-per-correct-
  completion metric definition.
- `plan-run-observability`: adds the supervision projection to `report`
  (JSON and human output) and to the dashboard, with read-only, non-mutating
  aggregation, and documents the JSON field models and limitations.
- `plan-operator-cli`: adds supervised job state to `opsx-plan status`
  including structured output for a registered job, and requires operator
  steering commands to return a durable request identity and a
  safe-boundary acknowledgement.

## Impact

- **Code:** `lib/supervisor/ledger.py` (forward-only migration chaining on the
  schema head: steering request identity and acknowledgement fields, and a
  durable notification watermark for reboot dedup); a read-only supervision
  projection collector on the orchestrator side (extending
  `lib/orchestrator/supervision.py` or a sibling module that reuses the
  existing inspect projection shape); `lib/orchestrator/cmd_status.py`,
  `lib/orchestrator/report.py`, and `lib/orchestrator/dashboard.py` (new
  supervisor section); `orchestrator/opsx-plan.py` (`status --json` and the
  supervision section wiring). No change to
  `lib/metrics/aggregator.py` grouping or attribution; the existing
  leaderboard input filter is reused unchanged.
- **Docs:** `core/plan-supervision.md` gains the observability and steering
  contract; `docs/opsx-plan-operator-workflow.md` updates the Monitoring
  section for the supervision projection and steering acknowledgements.
- **Tests:** new `tests/supervisor/test_supervision_report.py` covering the
  projection field model, steering request identity and acknowledgement,
  reboot dedup, notification-failure gate survival, identity linkage, and the
  cost-per-correct-completion definition; status/report/dashboard tests for
  the new section and unchanged unregistered output.
- **Dependencies:** builds on the archived `add-action-journal-dispatch`,
  `add-supervision-budgets`, `add-bounded-incident-recovery`, and
  `add-supervised-plan-lifecycle`; reuses the archived
  `register-supervised-model-roles` role vocabulary and the
  `plan-run-observability` leaderboard exclusion. Stdlib only; no new runtime
  dependency.
- **Compatibility:** no breaking changes. A plan with no registered
  supervised job produces no supervision section and its `status`, `report`,
  and dashboard output is unchanged.
