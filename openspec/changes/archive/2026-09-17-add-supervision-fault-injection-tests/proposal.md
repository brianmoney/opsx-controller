# Proposal: add-supervision-fault-injection-tests

## Why

The supervision stack is built and individually covered — ledger, action journal,
budgets, broker, execution lock, session bridge, lifecycle, acceptance, bounded
recovery, and watchdog each have a unit suite — but nothing proves the fault
matrix end to end. No test kills the real controller, supervisor service, and a
worker at the intent, dispatch, result, and verification checkpoints and then
starts a fresh service to observe real continuation or a correct human wait.
Restart survival, human-wait persistence, budget and attempt survival across
reset, and the "no exactly-once claim" rule currently rest on fixture-level
assertions rather than real-process evidence.

There is also no hermetic guard around these checks. The repository's only
global protection is `tests/__init__.py` clearing ambient `OPSX_*` variables;
nothing stops a supervision test from opening an external socket, making a paid
model call, or invoking a global installer. A fault-injection suite whose whole
value is that it is local and free must enforce that property itself.

## What Changes

- Add a new fault-injection suite, `tests/supervisor/test_supervision_faults.py`
  (the `tests/supervisor` package already has `__init__.py`), built on the
  existing loopback fake OpenCode API fixture (`FakeOpencodeServer` in
  `tests/supervisor/test_session_bridge.py`).
- Kill the real controller, the supervised service, and a fake worker with real
  local subprocesses at the intent, dispatch, result, and verification
  checkpoints, then start a fresh service and observe real continuation or a
  correct human wait from durable state, not a fixture method call.
- Cover lost events, duplicate responses, stale approval, a spoofed worker
  `approve` attempt, sandbox and authority bypass attempts, competing
  run/worker contention, a restart while a human wait is recorded, a budget
  reset, unknown cost, a wrong model identity, and false completion claims.
- Assert per scenario that the durable ledger and authority state remain correct
  and that no external effect is claimed exactly once.
- Add a fixture guard to the suite that prohibits external network access, paid
  model calls, and operator global installs or daemon provisioning, failing
  closed rather than silently allowing them.
- Document the fault matrix and the hermetic test policy in
  `core/plan-supervision.md`.
- No production behavior changes; stdlib only; no new runtime dependency and no
  plan-manifest key.

## Capabilities

### New Capabilities

(None. This change proves and locks existing `durable-plan-supervision` behavior
and adds no new system capability.)

### Modified Capabilities

- `durable-plan-supervision`: adds the end-to-end fault-injection contract — the
  required fault scenarios, the real-process kill-and-recover evidence, the
  no-exactly-once-effect assertion, and the hermetic fixture guard that enforces
  the local, unpaid test policy.
- `plan-run-observability`: adds the guarantee, verified by fault injection,
  that the read-only supervision projection reflects durable state after an
  interruption, a restart, or a reset rather than stale pre-interruption state,
  and never projects a killed job as completed.
- `plan-manifest-lifecycle`: adds the guarantee, verified by fault injection,
  that an interrupted or restarted supervised execution determines completion
  only from canonical plan, archive, and fast-check evidence re-derived after
  restart, never from a pre-interruption claim or a partial archive.

## Impact

- **Code:** tests only. New `tests/supervisor/test_supervision_faults.py`; a
  small fault-guard context manager defined in that suite; reuse of
  `FakeOpencodeServer` and the process-spawn/kill helper patterns from
  `tests/supervisor/test_singleton_lock.py` and
  `tests/supervisor/test_watchdog.py`. No `lib/` or `orchestrator/` production
  change.
- **Docs:** `core/plan-supervision.md` gains a fault-injection and test-policy
  section; `docs/opsx-plan-operator-workflow.md` notes that supervised
  verification runs hermetically.
- **Dependencies:** builds on the archived `add-action-journal-dispatch`,
  `add-supervision-budgets`, `add-supervised-plan-lifecycle`,
  `add-acceptance-review-stage`, `add-bounded-incident-recovery`,
  `add-watchdog-reconstitution`, and `enforce-broker-mediated-approvals`.
  Stdlib and runtime only; no external network, paid model, or global install is
  required to run the suite.
- **Compatibility:** no breaking changes. The change adds tests and
  documentation; unregistered legacy runs and all existing command behavior are
  unchanged.
