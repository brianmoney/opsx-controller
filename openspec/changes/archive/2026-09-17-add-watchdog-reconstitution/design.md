# Design: add-watchdog-reconstitution

## Context

See `proposal.md` — Why for motivation. The current state that shapes this
design:

- Supervised execution is one synchronous invocation:
  `lib/orchestrator/cmd_supervise.py::_activate_and_drive` (line 356) calls
  `lifecycle.start`/`lifecycle.resume`, records a fencing row, and runs the
  existing engine through `_drive_supervised_run` (line 339). Nothing re-drives
  a job after the process dies.
- The only long-running service surface is the endpoint host
  (`lib/orchestrator/supervision.py::ServiceEndpointHost`, line 790), created by
  `open_service_host` (line 991) over `open_service_session` (line 645). It
  binds the operator/worker sockets and loops in `poll` (line 921) /
  `serve_forever` (line 953). It serves broker requests only; it does not
  supervise jobs.
- Durable primitives the watchdog can reuse: fencing identity and quiescence
  (`lib/supervisor/lock.py::holder_is_live` line 167, `current_identity` line
  149, `record_fencing`); job states and waits
  (`lib/supervisor/lifecycle.py::open_human_wait` line 567,
  `list_waits` via the ledger, `TERMINAL_JOB_STATES` line 50); uncertain
  actions (`ledger.list_uncertain_actions`, `journal_dispatch.reconcile_pending`
  line 1108); process-interruption recovery and bounded attempts
  (`recovery.reconcile_process_interruption` line 1398,
  `budgets.record_incident_attempt` line 856, `budgets.backoff_delay` line 880,
  `budgets.check_execution_deadline` line 815); session reconnect/lookup
  (`session_bridge.JournaledSessionBridge` line 1200, `lookup_session` line
  819, `primary_session_linkage` line 1846).
- `lib/supervisor/ledger.py` is at `CURRENT_SCHEMA_VERSION = 8` (line 38) with
  forward-only migrations; `incident_attempts` (line 449) already persists
  attempt counts across `opsx-plan reset`. The package must not import
  `lib.orchestrator`, `lib.metrics`, `lib.pricing`, or `lib.models`.
- The only clock seam is `lib/supervisor/clock.utcnow()` (line 14), which tests
  monkeypatch; there is no monotonic clock in the package.
- `core/plan-supervision.md` already fixes the lock/fencing contract, the human
  wait, the broker, and bounded incident recovery; this change adds the
  watchdog contract on top. The sibling `add-supervision-observability` change
  also plans a `v8 → v9` ledger migration, so the watchdog migration must chain
  on whatever head exists when it lands.

## Goals / Non-Goals

**Goals:**

- A deterministic watchdog whose decisions are pure functions of durable state
  and the clock, testable without a live service or a real model.
- Three independent signals and a single classification vocabulary that make a
  quiet, stalled, or dead job distinguishable from an expected human wait.
- Boot-scan reconciliation that reconnects an existing session before it ever
  respawns, and reconstitution gated on verified quiescence.
- Bounded, reset-surviving restart accounting so a crash loop cannot spin.
- Append-only reconstitution evidence readable read-only by the operator.

**Non-Goals:**

- Creating the systemd unit or any OS service unit (owned by
  `add-supervision-service-packaging`).
- Changing incident-repair or budget policy; the watchdog consumes them.
- Changing the `report`/`status`/dashboard projection shape (owned by
  `add-supervision-observability`); this change only records observation state.
- Any behavior change for unregistered, legacy runs.

## Decisions

### D1. A new client-neutral `lib/supervisor/watchdog.py` owns classification and reconstitution

Classification is durable-state logic, so it belongs in the stdlib-only package
where it can be tested without `lib.orchestrator` on the import path. The
module holds a pure `classify(...)` over a `JobSignals` value and a thin
`Watchdog` runner. Reconnect and re-drive are injected as callables, so the
package never imports the orchestrator and the orchestrator supplies its
session/engine adapters in production.

Alternative considered: put the loop in `lib/orchestrator/supervision.py`. That
would tie a testable decision function to socket and engine wiring and break the
package's no-orchestrator-import discipline.

### D2. Liveness, progress, and deadline are derived, never heartbeat-persisted

- **Liveness** is the existing fencing identity check: the recorded
  `(pid, process_start, boot_id)` matches a live process on the current boot
  (`lock.holder_is_live`). A bare PID is never proof. Reconstitution additionally
  requires the kernel-held flock to be free, under the existing quiesced-takeover
  contract.
- **Progress** is the maximum durable timestamp across the job row, recent
  actions (`updated_at`/`dispatched_at`), incidents (`updated_at`), and evidence
  (`recorded_at`), compared against a progress window and a stall threshold.
- **Deadline** reuses `budgets.check_execution_deadline` over execution elapsed
  time, which already excludes human-wait duration.

Alternative considered: persist an explicit worker heartbeat. The worker
endpoint's `heartbeat` verb is currently a no-op echo, and adding a heartbeat
writer would put a new write on the hot path and duplicate the fencing identity
the lock already records. Deriving liveness from the fencing record keeps one
identity authority.

### D3. Restart backoff reuses incident-attempt accounting under a stable restart signature

Reconstitution attempts are recorded through `budgets.record_incident_attempt`
under a stable `watchdog_restart:<plan>` signature, so the existing
`max_incident_attempts` bound applies and `incident_attempts` survives
`opsx-plan reset` unchanged. The delay between attempts is
`budgets.backoff_delay(count)` (capped). Because both the count and the last
event timestamp are durable, the next-allowed time is recomputed at boot rather
than stored separately, so backoff survives a restart with no extra state.

Alternative considered: a dedicated restart-counter table. Rejected — it would
duplicate the attempt signature/count contract and could drift from the incident
bound.

### D4. The service host owns the loop; a CLI subcommand exposes a single tick

`open_service_host` runs the boot-scan reconciliation before it serves, and
`ServiceEndpointHost.poll`/`serve_forever` run a tick when the interval has
elapsed; `stop`/`close` end the loop. A `supervise watchdog` handler runs the
same runner against the service-owned ledger with no socket binding, so an
operator (and the test suite) can run one deterministic tick with `--once`
without a live service or the execution lock.

Alternative considered: a separate watchdog daemon/binary. Rejected: the plan
calls for the consolidated `supervise` surface, and the OS unit is explicitly
out of scope.

### D5. Reconstitution is reconnect-first and re-drives the existing engine only after quiescence

The decision order per job is fixed:

1. If the job is terminal, do nothing.
2. If an open human wait exists, classify `expected_human_wait` and take no
   action, however long it lasts (the deadline signal does not fail it).
3. If an uncertain/unreconciled action exists, record a blocking event and stop;
   no duplicate dispatch until evidence reconciles it.
4. If a recorded session is still live, reconnect/adopt it and record a
   `reconnected` event; never respawn.
5. If the owner is live, do not interrupt it; a stalled-but-live job is surfaced
   rather than killed.
6. Only for a `dead`, quiesced job, apply the bounded restart backoff and
   reconstitute by calling the existing recovery/engine adapter (which runs
   `reconcile_process_interruption` and the existing run loop). No new DAG,
   stage machine, or dispatcher is introduced.

Alternative considered: have the watchdog kill and respawn a stalled-but-live
job. Rejected: it would interrupt live work, and the spec requires reconstitution
only after verified quiescence.

### D6. A forward-only `v8 → v9` migration adds an append-only `watchdog_events` table

`watchdog_events(id, job_id, kind, classification, reason, detail, created_at)`
with a `job_id` foreign key and an insert-only discipline; new ledger APIs
`record_watchdog_event` and `list_watchdog_events`. Classification is a pure
live computation; only classification *transitions* and reconstitution events
(reconnect, respawn, blocked, bounded) are appended, so the table cannot grow on
every idle tick. No existing table, JSON state, or telemetry schema changes.

The migration chains on whatever head exists at merge time (the sibling
observability change also plans a `v8 → v9`; whichever lands second becomes
`v9 → v10`) and keeps the existing named newer-than-code version error.

### D7. Observation is read-only and separate from per-change usage

The watchdog records its state in the service-owned ledger; the `supervise
watchdog` JSON output and the read-only supervision projection read it without
the lock or a live service. Watchdog/supervisor activity is never written into
per-change telemetry and never enters the legacy model leaderboard, which
already excludes the supervisor family at the aggregation input.

## Risks / Trade-offs

- **Misclassifying a live job as dead and interrupting work.** → `dead`
  requires verified quiescence (flock free *and* no live matching identity), and
  a live owner is never interrupted; a stalled-but-live job is only surfaced.
- **A crash loop spinning restarts.** → Reconstitution attempts are bounded by
  `max_incident_attempts` under a stable signature with a capped backoff, and
  the count survives `opsx-plan reset`; the bound surfaces an operator blocker.
- **False progress stalls from a long single action.** → The progress/stall
  windows are module-level constants (injectable in tests) and are tuned to the
  action timeout; the deadline signal is separate so a slow-but-progressing job
  is not treated as dead.
- **Test flakiness from real processes and wall-clock time.** → Tests use real
  local subprocesses with fake inputs, a monkeypatched `clock.utcnow`, injected
  sleep/thresholds, and a loopback fake API; no external network or paid model.
- **Schema-head collision with the sibling observability migration.** → The
  migration is self-contained and version-checked and chains on the head at
  merge time; a rebase only adjusts the from-version.
- **Tick cost on a large ledger.** → Classification reads bounded projections
  and short WAL transactions; the boot scan is bounded to non-terminal jobs.

## Migration

- Ledger: forward-only `v8 → v9` (or the current head at merge time), additive
  table only; older ledgers migrate, newer failures keep the existing named
  version error. No existing row is rewritten.
- No JSON execution-state change, no telemetry schema change, and no operator
  action for unregistered plans.

## Open Questions

- The default progress and stall window values are implementation constants
  rather than contract terms; they can be tuned against the existing action
  timeouts during implementation without changing the specs.
