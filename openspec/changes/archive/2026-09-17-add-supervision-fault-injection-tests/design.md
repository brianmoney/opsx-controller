# Design: add-supervision-fault-injection-tests

## Context

See `proposal.md` — Why for motivation. The current state that shapes this
design:

- A reusable loopback fake OpenCode API fixture already exists:
  `tests/supervisor/test_session_bridge.py::FakeOpencodeServer` (line 359) over
  `FakeOpencodeState` (line 47), with fault knobs for a dropped launch
  acknowledgement (`drop_ack_once`), a held prompt record (`hold_prompt_record`),
  a slow server (`slow`), a busy/never-completing prompt
  (`FAKE_PROMPT_NEVER_COMPLETES`, line 194), a scripted SSE stream
  (`FAKE_EVENT_SCRIPT`, line 341), and a disconnected stream
  (`FAKE_EVENT_DISCONNECT`, line 348). It binds `127.0.0.1:0` only
  (`ThreadingHTTPServer`, line 365) and is already imported cross-file by
  `tests/supervisor/test_agent_contracts.py` (line 660), so reuse is established
  precedent.
- Real local process kill/restart patterns already exist in
  `tests/supervisor/test_singleton_lock.py`: `spawn_holder` (line 215) launches a
  `sys.executable -c` helper and waits for a stdout handshake, `_kill` (line 252)
  reaps it, and `_close_streams` (line 119) releases pipes. `test_watchdog.py`
  has `spawn_live_process` (line 140) and a monkeypatchable
  `lib/supervisor/clock.utcnow` (line 524). Neither suite kills a full
  controller/service/worker at named checkpoints.
- The service host already exposes the seams a fault suite needs:
  `lib/orchestrator/supervision.py::set_transport` (line 867),
  `ServiceEndpointHost` (line 1208) with `run_boot_scan`/`maybe_tick`,
  `open_service_host` (line 1483), `launch_session_server` (line 1609), and
  `_watchdog_session_is_live` (line 1454). Durable state lives at
  `lib/supervisor/ledger.py` (`CURRENT_SCHEMA_VERSION = 10`, `open_ledger` line
  2863).
- Loopback-only egress is already a runtime rule:
  `lib/supervisor/session_bridge.py::parse_loopback_address` (lines 225-312)
  refuses non-loopback hosts, and
  `lib/supervisor/agent_contracts.py::evaluate_transport` /
  `assert_pre_prompt_transport` (lines 1041, 1244) enforce it before a prompt.
- The only existing hermetic guard is `tests/__init__.py` (lines 22-41), which
  deletes ambient `OPSX_*` variables for the test process. There is no socket
  guard, no paid-model guard, and no global-install guard, and the plan's
  `test_supervision_faults.py` does not exist.
- `core/plan-supervision.md` defines the journal/evidence contract (`No
  exactly-once claim`, lines 383-410), the uncertain-action rules (lines
  449-468), the bounded incident recovery, and the watchdog, but says nothing
  about fault injection or the local, unpaid test policy, which today only lives
  in `openspec/plans/durable-plan-supervision-plan.md` (lines 125-128, 797-832).

## Goals / Non-Goals

**Goals:**

- Prove the supervision fault matrix end to end with real local processes and a
  loopback fake API, requiring no external network, paid model, or global
  install.
- Kill the real controller, the supervised service, and a fake worker at the
  intent, dispatch, result, and verification checkpoints, then start a fresh
  service and observe real continuation or a correct human wait from durable
  state.
- Assert per scenario that the durable ledger and authority state stay correct
  and that no external effect is claimed exactly once.
- Enforce the test policy with a fixture guard that fails closed.

**Non-Goals:**

- Real inexpensive-model qualification, external network tests, and operator
  global installs (explicitly out of scope in the plan).
- Any production behavior change. This change touches tests and documentation
  only; no `lib/`, `orchestrator/`, schema, or manifest change.
- Creating the OS service unit or provisioning accounts (owned by
  `add-supervision-service-packaging`).

## Decisions

### D1. One new suite in the existing `tests/supervisor` package, reusing the shared fake server

Add `tests/supervisor/test_supervision_faults.py`; the package already has
`__init__.py` and unittest discovery requires it. Import `FakeOpencodeServer`
from `tests.supervisor.test_session_bridge` exactly as `test_agent_contracts.py`
already does, rather than duplicating an HTTP fixture. Any new fault knob needed
by the matrix (for example a one-shot duplicate response) is added to the shared
`FakeOpencodeState`/server so both suites see the same semantics.

Alternative considered: a separate fixture module. Rejected for now — it would
fork the fake API and risk the two copies drifting; the cross-file import
precedent already exists.

### D2. A real kill/restart harness with handshakes, not sleeps

The suite runs the real controller (`orchestrator/opsx-plan.py`), the supervised
service host, and a fake worker as real subprocesses, using the
`test_singleton_lock` pattern: an inline `sys.executable -c` helper (or the real
launcher) plus a ready-file/stdout handshake that signals the checkpoint was
reached. Killing uses `Popen.kill()` then `wait(timeout=...)` in a registered
`addCleanup`, never `time.sleep`. Each scenario then starts a fresh service
process pointing at the same service-owned ledger and store and observes the
reconciled result.

The four checkpoints are defined by the durable boundary they sit on, so a kill
there is meaningful rather than timing-dependent:

- **intent** — after the action intent is journaled but before the transactional
  dispatch record / side effect;
- **dispatch** — after the dispatch record exists and the side effect is
  launched, before the result is observed;
- **result** — after the fake API produced a result, before evidence
  reconciliation;
- **verification** — after an independent verifier/review began, before
  completion or archive is recorded.

Alternative considered: kill the process after a fixed delay. Rejected as flaky;
the handshake makes the checkpoint deterministic.

### D3. The fixture guard is fail-closed and enforced in child processes too

The guard is a context manager installed by the suite's `setUp`/`setUpClass`. It
(a) monkeypatches `socket.socket.connect`/`create_connection` in the test process
to allow only `AF_UNIX` and loopback (`127.0.0.1`, `::1`) and raise a named
guard error otherwise; (b) removes paid-model credentials from the environment
and rejects real provider model identifiers, permitting only the fake
provider/model values the suite injects; and (c) blocks operator global
installers and daemon provisioning by refusing those subprocess commands.

Because the suite spawns real subprocesses, the parent-process monkeypatch does
not cover a child on its own. The harness therefore launches every helper
through a tiny in-repo guard preamble that installs the same socket/credential
guard inside the child before it runs the target, and the fake API address is
asserted to be loopback. The guard fails closed: a non-loopback connect, a paid
credential, or an installer command fails the check rather than being silently
allowed.

Alternative considered: monkeypatch only in the parent. Rejected — it would give
false assurance for the very subprocesses the matrix kills and restarts.

### D4. Fault scenarios are injected at the durable seams, not by faking outcomes

Lost events, duplicate responses, stale approval, spoofed worker approval,
bypass attempts, and contention are produced through the real seams: the fake
server's existing knobs, the broker/authority endpoints, the worker-domain
subprocess, and competing lock/run processes. The suite does not stub the
component under test; it asserts on the durable ledger rows, authority receipts,
and the read-only projection after the fault.

Mapping from required scenario to mechanism:

| Scenario | Mechanism |
| --- | --- |
| Lost event / lost acknowledgement | `drop_ack_once`, `FAKE_EVENT_DISCONNECT`, poll fallback |
| Duplicate response | fake-server duplicate knob; assert one journal effect, one budget effect |
| Stale approval | broker material-revision fixture with an outdated revision |
| Spoofed worker `approve` | real worker-domain subprocess calling the broker/endpoints |
| Sandbox/authority bypass | worker-domain write attempt against the authority store; guard |
| Competing contention | two mutating processes against one worktree execution lock |
| Restart during human wait | kill after `open_human_wait`, fresh service, receipt-scan wake |
| Budget reset / unknown cost | `reset` between identical attempts; unpriceable model call |
| Wrong model | recorded vs observed model-identity mismatch under model policy |
| False completion | kill at result/verification, then assert completion derives from evidence |

### D5. Read-only assertions reuse the existing projection

Post-fault correctness for the observability requirement is read through
`lib/orchestrator/supervision.py::project_job`/`project_registered_job` and the
existing `status`/`report` JSON paths, never by mutating the ledger. This keeps
the fault suite independent of the projection's internals and exercises the same
surface an operator sees.

### D6. The test policy is documented in the contract

`core/plan-supervision.md` gains a fault-injection and test-policy section: the
matrix, the kill/restart evidence rule, the no-exactly-once-effect assertion, and
the hermetic guard (loopback fake servers, real local subprocesses, temporary
sandboxes permitted; external network, paid models, and global installs
prohibited). This moves the policy from a plan comment into the client-neutral
contract.

## Risks / Trade-offs

- **Real-process timing flakiness.** → Checkpoints are handshake-driven, kills
  use `Popen.kill()` + `wait`, waits are bounded with explicit timeouts, and
  every process/handle is reaped in `addCleanup`.
- **A parent-only network guard gives false confidence.** → The guard is
  installed in each spawned child through the guard preamble, and the fake API
  address is asserted loopback.
- **Guard false positives breaking legitimate local subprocess use.** → The
  guard allows `AF_UNIX` and loopback and is scoped to the fault suite, leaving
  the existing suites' behavior unchanged.
- **Schema-head coupling.** → This change adds no migration and no schema
  change; it only reads the durable state the other supervision changes created.
- **Overlap with existing unit coverage.** → The matrix asserts end-to-end
  durable consequences after a real kill; the existing per-module suites remain
  the fast feedback layer and are not replaced.

## Migration

None. No ledger migration, no JSON execution-state change, no telemetry schema
change, and no operator action. The change is additive tests plus documentation.

## Open Questions

- Whether the new duplicate-response knob belongs on the shared
  `FakeOpencodeState` or a thin subclass in the fault suite; implementation can
  decide without changing the specs.
- The exact guard error names are implementation details and are not fixed by
  the requirements.
