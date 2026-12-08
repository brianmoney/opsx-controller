# Tasks: add-supervision-fault-injection-tests

## 1. Hermetic fixture guard

- [x] 1.1 Define a fail-closed `hermetic_supervision` guard context manager for
  `tests/supervisor/test_supervision_faults.py` that, for the duration of the
  suite, allows only `AF_UNIX` and loopback (`127.0.0.1`, `::1`) socket
  connections, rejects real provider credentials and non-fake model
  identifiers, and refuses operator global-install or daemon-provisioning
  commands, raising a named guard error on any attempt
- [x] 1.2 Provide a child-process guard preamble that installs the same
  socket/credential guard inside every spawned real subprocess before it runs
  its target, and assert every fake API address used by the suite is loopback
- [x] 1.3 Add self-tests for the guard: a non-loopback connect is refused, a
  paid-model credential/identifier is refused, an installer command is refused,
  and a loopback connection to the fake server is permitted

## 2. Real kill/restart harness

- [x] 2.1 Add a harness base class that creates the standard supervisor test
  fixtures (temp repo/worktree/storage, `ledger.open_ledger`,
  `register_job`, `OPSX_SUPERVISOR_STATE_FILE`) and reaps every process and
  handle in `addCleanup`
- [x] 2.2 Spawn the real controller (`orchestrator/opsx-plan.py`), the
  supervised service host, and a fake worker as real local subprocesses using
  ready-file/stdout handshakes (the `test_singleton_lock` pattern), with no
  `time.sleep`-based synchronization
- [x] 2.3 Implement checkpoint kills at the durable boundaries — intent (intent
  journaled, before dispatch record/side effect), dispatch (dispatch record
  exists, side effect launched, before result), result (fake API result
  produced, before evidence reconciliation), and verification (verifier/review
  started, before completion/archive) — killing via `Popen.kill()` and
  `wait(timeout=...)`
- [x] 2.4 Implement fresh-service restart that reopens the same durable store
  and reconciles from ledger/authority state, exposing whether the job
  continued or recorded a human wait through the real process

## 3. Fault matrix scenarios

- [x] 3.1 Lost event and lost acknowledgement: use `drop_ack_once`,
  `FAKE_EVENT_DISCONNECT`, and authoritative poll fallback; assert the action is
  still reconciled from durable state
- [x] 3.2 Duplicate response: extend the shared fake server with a one-shot
  duplicate knob if needed and assert deduplication/re-observation yields one
  journal effect and one budget effect
- [x] 3.3 Stale approval: assert a stale material revision does not satisfy a
  gate while an unrelated update does not invalidate a valid one
- [x] 3.4 Spoofed worker `approve`: a real worker-domain subprocess attempting
  `approve`, `reset`, or run in a registered job is refused, no gate is
  released, and authority state is unchanged
- [x] 3.5 Sandbox/authority bypass: a worker-domain write against the authority
  store is denied and the guard refuses a non-loopback egress attempt
- [x] 3.6 Competing run/worker contention: two mutating processes contend for
  one worktree execution lock and mutual exclusion holds with no interleaved
  state corruption
- [x] 3.7 Restart during a recorded human wait: kill after `open_human_wait`,
  restart a fresh service, assert the wait stays durable and is woken only by
  the durable receipt scan with no polling or recovery
- [x] 3.8 Budget reset and unknown cost: assert reservations and incident/restart
  attempt signatures survive `opsx-plan reset`, and an unknown-cost dispatch
  blocks with a named error rather than being treated as free
- [x] 3.9 Wrong model: assert a recorded-versus-observed model-identity mismatch
  under the model policy fails closed
- [x] 3.10 False completion: kill at the result and verification checkpoints and
  assert completion is derived from canonical plan/archive/fast-check evidence,
  never from the killed worker's claim, and a partial archive is not done

## 4. Durable-correctness and projection assertions

- [x] 4.1 After each scenario, assert the durable ledger and authority state are
  correct and that no external effect is claimed exactly once (dedup/re-observe
  before replay; unknown/interrupted never treated as free or complete)
- [x] 4.2 Assert the read-only supervision projection (`project_job`/
  `project_registered_job`, `status`/`report` JSON) reflects the reconciled
  durable state after the kill/restart/reset — uncertain action, human wait,
  retained usage, or bounded incident — and never projects the killed job as
  completed
- [x] 4.3 Assert unregistered legacy runs and existing command output are
  unchanged by the suite

## 5. Documentation

- [x] 5.1 Add a fault-injection and test-policy section to
  `core/plan-supervision.md` covering the matrix, the checkpoint
  kill-and-recover evidence rule, the no-exactly-once-effect assertion, and the
  hermetic guard (loopback fake servers, real local subprocesses, and temporary
  sandboxes permitted; external network, paid models, and global installs
  prohibited)
- [x] 5.2 Update `docs/opsx-plan-operator-workflow.md` to note that supervised
  verification runs hermetically with no external network, paid model, or
  global install

## 6. Validation

- [x] 6.1 Run `python3 -m unittest discover -t . -s tests` and
  `node tests/opencode/test-opsx-usage-emitter.js` from the repository root and
  fix failures
- [x] 6.2 Run `openspec validate add-supervision-fault-injection-tests --strict`
  and fix failures
