# Tasks: add-watchdog-reconstitution

## 1. Ledger: append-only reconstitution events

- [x] 1.1 Add a forward-only migration in `lib/supervisor/ledger.py`, chained
  on the schema head at merge time (currently v8 → v9): create
  `watchdog_events(id, job_id, kind, classification, reason, detail,
  created_at)` with a foreign key to `jobs` and an insert-only discipline;
  keep the migration additive and keep the named newer-than-code version error;
  account for the sibling `add-supervision-observability` `v8 → v9` migration by
  chaining on whatever head exists
- [x] 1.2 Add ledger APIs `record_watchdog_event(job_id, kind, classification,
  reason, detail=None)` and `list_watchdog_events(job_id, limit=None)`; the
  record is append-only and survives a reopen

## 2. Signals and classification in `lib/supervisor/watchdog.py`

- [x] 2.1 Create `lib/supervisor/watchdog.py` (stdlib only, no
  `lib.orchestrator`/`lib.metrics`/`lib.pricing`/`lib.models` import) defining a
  `JobSignals` value (`liveness`, `progress`, `deadline`, plus the observed
  timestamps) and a pure `classify(...)` returning exactly one of `live`,
  `quiet`, `stalled`, `dead`, or `expected_human_wait`, with
  `expected_human_wait` taking precedence and `dead` requiring verified
  quiescence
- [x] 2.2 Implement the three independent signal derivations: liveness from the
  recorded fencing identity (`lib/supervisor/lock.py::holder_is_live`, never a
  bare PID); progress from the maximum durable timestamp across the job row,
  recent actions, incidents, and evidence against the progress/stall windows;
  deadline from `budgets.check_execution_deadline` (execution-elapsed, human
  wait excluded) with module-level, injectable window constants
- [x] 2.3 Add named error classes for the watchdog family (for example a
  bounded-restarts error and a quiescence/refusal error) and expose the
  classification result as data without performing any side effect

## 3. Bounded reconstitution and restart backoff

- [x] 3.1 Record each reconstitution attempt through
  `budgets.record_incident_attempt` under a stable `watchdog_restart:<plan>`
  signature so the job's `max_incident_attempts` bound applies; compute the
  delay with `budgets.backoff_delay` and recompute the next-allowed time from
  the durable count plus the last event timestamp (no separate counter)
- [x] 3.2 When the bound is reached, refuse further automatic reconstitution
  with the named bounded-restarts state, record an append-only blocked event,
  and surface an actionable operator blocker; confirm the count is unchanged by
  `opsx-plan reset`
- [x] 3.3 Gate reconstitution on verified quiescence (kernel-held flock free
  and no live process matching the recorded fencing identity); refuse with the
  named error while a live owner remains, even if the flock was released, and
  record which prior owner was replaced

## 4. Watchdog runner: boot scan, reconnect, and no-action rules

- [x] 4.1 Implement the `Watchdog` runner over a job projection: enumerate
  registered non-terminal jobs, compute signals, classify, and record only
  classification transitions and reconstitution events (not every idle tick);
  reconnect and re-drive are injected callables so the package stays
  client-neutral
- [x] 4.2 Implement the fixed decision order: terminal → no-op; open human wait
  → `expected_human_wait` and no LLM/dispatch/recovery/reconstitution action;
  unreconciled uncertain action → record blocking event and stop; live recorded
  session → reconnect/adopt and record `reconnected`; live owner → surface,
  never interrupt; only a dead, quiesced job → bounded reconstitution through
  the injected existing-engine/recovery adapter
- [x] 4.3 Implement the boot-scan reconciliation entry point that runs on
  service start and reconciles each non-terminal job against the ledger and
  authoritative state, attempting reconnect before any respawn

## 5. Service-host and CLI integration

- [x] 5.1 Wire the watchdog into
  `lib/orchestrator/supervision.py::ServiceEndpointHost`/`open_service_host`:
  run the boot-scan reconciliation before serving and run a tick from
  `poll`/`serve_forever` when the interval elapses, with `stop`/`close` ending
  the loop; supply the production reconnect and re-drive adapters
  (`session_bridge` lookup/adopt and the existing
  `cmd_supervise._drive_supervised_run` engine path)
- [x] 5.2 Add a `cmd_supervise_watchdog` handler in
  `lib/orchestrator/cmd_supervise.py` that runs the deterministic loop or a
  single tick with `--once`, reports classification and recent reconstitution
  events in human and `--json` form, requires neither the execution lock nor a
  live service, and fails closed with the named unknown-job error when no
  registered job exists
- [x] 5.3 Register the `watchdog` subcommand (with `--once`, `--interval`, and
  `--json`) in the `opsx-plan supervise` parser in `orchestrator/opsx-plan.py`,
  leaving the existing subcommands unchanged

## 6. Read-only observation surfacing

- [x] 6.1 Expose the current classification, the three separate signals, the
  restart-attempt state, and recent reconstitution events through the read-only
  watchdog report, without mutating the ledger, acquiring the execution lock,
  or requiring a live service
- [x] 6.2 Confirm watchdog/supervisor activity stays out of the legacy
  telemetry schema and the per-change model leaderboard, reusing the existing
  `filter_leaderboard_records` exclusion, and that unregistered plans expose no
  watchdog state

## 7. Documentation

- [x] 7.1 Add a "Watchdog and reconstitution" section to
  `core/plan-supervision.md` covering the deterministic service-owned loop with
  no control-channel dependency, the three signals, the classification
  vocabulary, boot-scan reconciliation with reconnect before respawn,
  quiescence-gated reconstitution, the persisted bounded restart backoff, the
  no-action rule for an expected human wait, and the append-only reconstitution
  events
- [x] 7.2 Update `docs/opsx-plan-operator-workflow.md` for the
  `opsx-plan supervise watchdog` surface and the read-only reconstitution-event
  reporting

## 8. Tests

- [x] 8.1 Add `tests/supervisor/test_watchdog.py` (the `tests/supervisor`
  package already has `__init__.py`) asserting each classification (`live`,
  `quiet`, `stalled`, `dead`, `expected_human_wait`), the three independent
  signals, and `expected_human_wait` precedence, using a monkeypatched
  `clock.utcnow` and injectable window constants
- [x] 8.2 Extend `tests/supervisor/test_watchdog.py` to assert boot-scan
  reconciliation, reconnect-before-respawn (a live session is adopted, not
  respawned), quiescence-gated reconstitution (a live owner blocks it), refusal
  to act on an expected human wait across many ticks, and unreconciled
  uncertain-action blocking, using real local subprocesses with fake inputs and
  a loopback fake API (no external network, no paid model)
- [x] 8.3 Extend `tests/supervisor/test_watchdog.py` to assert the persisted
  bounded restart backoff, the named bounded-restarts refusal at the bound, and
  count survival across a simulated reset; assert append-only reconstitution
  events survive a ledger reopen
- [x] 8.4 Add CLI coverage for `opsx-plan supervise watchdog --once`/`--json`
  (classification and event reporting, named unknown-job failure without a
  registered job) and a regression assertion that unregistered runs and the
  legacy leaderboard are unchanged

## 9. Validation

- [x] 9.1 Run `python3 -m unittest discover -t . -s tests` and
  `node tests/opencode/test-opsx-usage-emitter.js` from the repository root and
  fix failures
- [x] 9.2 Run `openspec validate add-watchdog-reconstitution --strict` and fix
  failures
