# Proposal: add-watchdog-reconstitution

## Why

Supervised execution is durable in the ledger, but nothing supervises it across
a restart. `opsx-plan supervise start`/`resume` drive the run engine inline in
one process (`lib/orchestrator/cmd_supervise.py::_activate_and_drive`); when
that process dies, the service host comes back with no boot reconciliation, no
way to tell a live job from a quiet, stalled, or dead one, and no bounded
automatic reconstitution. The service-owned session and the durable human wait
already exist, so the missing piece is the deterministic loop that observes the
real session, reconnects before respawning, and wires reconstitution into
bounded incident recovery.

## What Changes

- Add a deterministic, service-owned watchdog loop with no terminal or control
  channel dependency: each tick is a function of durable ledger state, the
  authoritative plan state, the recorded fencing identity, and the clock.
- Model liveness, progress, and deadline as three independent signals and
  classify each supervised job as `live`, `quiet`, `stalled`, `dead`, or
  `expected_human_wait`.
- On boot, scan registered non-terminal jobs and reconcile each against the
  ledger and authoritative state, attempting to reconnect an existing session
  before any respawn.
- Persist bounded restart backoff in the ledger so a crash/restart loop is
  bounded by the job's incident-attempt limit and survives `opsx-plan reset`.
- Gate reconstitution on verified quiescence of the prior worker, reusing the
  execution-lock fencing contract (kernel lock free and no live process
  matching the recorded identity), and record every reconstitution event.
- Treat an unreconciled uncertain action as blocking: no duplicate dispatch or
  recovery action until evidence reconciles it.
- Take no LLM or recovery action for an expected human wait; the wait is normal
  durable state and only the receipt scan wakes it.
- Record durable reconstitution events and surface watchdog classification and
  reconstitution events read-only to the operator.
- Keep legacy unregistered runs, the existing lifecycle/broker surface, and the
  implement/review/archive loop unchanged. The OS service unit is not created
  here; that belongs to `add-supervision-service-packaging`.

## Capabilities

### New Capabilities

(None. The watchdog extends the existing `durable-plan-supervision` capability.)

### Modified Capabilities

- `durable-plan-supervision`: adds the deterministic service-owned watchdog
  loop, the separate liveness/progress/deadline signals, the job
  classification vocabulary, boot-scan reconciliation with reconnect before
  respawn, quiescence-gated reconstitution, blocking on unreconciled uncertain
  actions, persisted bounded restart backoff, no action during an expected
  human wait, and durable reconstitution event records.
- `plan-run-observability`: adds the watchdog classification and reconstitution
  events to the read-only supervision observation state without changing the
  legacy telemetry schema or including watchdog/supervisor entries in the model
  leaderboard.
- `plan-operator-cli`: adds the watchdog tick/report surface to the
  `opsx-plan supervise` namespace and surfaces reconstitution events to the
  operator read-only, without acquiring the execution lock or contacting a live
  service.

## Impact

- **Code:** new `lib/supervisor/watchdog.py` (stdlib-only classification and
  bounded reconstitution loop, no `lib.orchestrator` import); a forward-only
  `lib/supervisor/ledger.py` migration for reconstitution events and restart
  backoff; reuse of `lib/supervisor/lock.py` (fencing identity and quiescence),
  `lib/supervisor/session_bridge.py` (reconnect/lookup),
  `lib/supervisor/recovery.py` (`reconcile_process_interruption`, bounded
  recovery), `lib/supervisor/budgets.py` (`backoff_delay`,
  `record_incident_attempt`, `check_execution_deadline`), and
  `lib/supervisor/lifecycle.py` (states, waits); the
  `ServiceEndpointHost`/`open_service_host` service loop in
  `lib/orchestrator/supervision.py` runs the boot scan and periodic tick; a
  `supervise watchdog` handler in `lib/orchestrator/cmd_supervise.py` and its
  `orchestrator/opsx-plan.py` parser wiring.
- **Docs:** `core/plan-supervision.md` gains a "Watchdog and reconstitution"
  section; `docs/opsx-plan-operator-workflow.md` documents the watchdog
  surface.
- **Tests:** new `tests/supervisor/test_watchdog.py` (the `tests/supervisor`
  package already has `__init__.py`) using real local processes, fake inputs, a
  fake clock, and a loopback fake API; plus status/inspect coverage.
- **Dependencies:** builds on the archived `add-supervised-plan-lifecycle`,
  `add-acceptance-review-stage`, and `add-bounded-incident-recovery`; reuses
  the existing `run_id`/action/incident identity and fencing contracts. Stdlib
  only; no new runtime dependency and no plan-manifest key.
- **Compatibility:** no breaking changes. A plan with no registered supervised
  job produces no watchdog state and no behavior change.
