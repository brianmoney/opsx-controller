# Proposal: add-process-singleton-lock

## Why

The durable-plan-supervision plan gives a supervised job permanent,
ledger-recorded ownership of a worktree, but nothing today arbitrates between
competing mutating processes: two `opsx-plan run` invocations, a `run` and a
`reset`, or an ordinary run and a supervised execution can interleave state
writes and dispatch in the same worktree. The archived
`define-supervision-ledger-contract` change deliberately deferred this — its
contract records ownership fields and states that "arbitration between
mutating processes (the worktree execution lock) is a later change". This is
that change. It separates permanent job ownership (durable ledger state) from
a worktree execution lock (held only while a mutating command executes), so
competing mutating commands cannot race, a stale owner can be safely fenced
and taken over, and a human approval or diagnostic is never blocked behind a
held execution lock.

## What Changes

- Add a per-worktree execution lock, acquired by the mutating `opsx-plan`
  paths (`run`, `reset`, and the single-change handler shared by `opsx-run`
  and its documented alias `opsx-plan run-one`, plus later supervised
  recovery), that refuses a second concurrent mutating process with a named
  error.
- Record lock ownership as a durable fencing record carrying the process id,
  the process start time, and the boot identity — never a bare PID — so a
  stale owner is distinguishable from a live one across PID reuse and reboots.
- Fence stale owners by verifying the previous worker is quiesced (the
  kernel-held file lock is released and the recorded identity no longer
  matches a live process) before takeover; refuse takeover of a live owner.
- Persist fencing records and boot identity for supervised jobs in the
  supervisor ledger, keeping permanent job ownership distinct from the held
  lock; refuse a second supervised execution for the same worktree at the
  lock as well as at registration.
- Keep approval/acceptance receipts and pause/steer requests off the
  execution lock: they are (or, for supervised jobs, become) broker database
  transactions with a durable wake-up, so a human wait that retains ownership
  cannot block approval.
- Keep legacy ordinary runs working without the supervisor ledger or a
  separate principal: an ordinary run acquires the same file lock with no
  backend dependency, and behavior is unchanged except the one intentional
  new rejection — an ordinary mutating run that would race a supervised
  execution is refused with a documented named error.
- Keep independent diagnostics (`doctor`, `status`, `logs`, `report`,
  `dashboard`) runnable without acquiring the lock.
- Extend `core/plan-supervision.md` with the ownership-vs-lock distinction,
  the fencing-record identity semantics, quiesced-verified takeover, and the
  receipt exclusion.
- Add `tests/supervisor/test_singleton_lock.py` covering mutual exclusion,
  verified-quiesced takeover, live-owner refusal, lock-free receipts, legacy
  compatibility including the documented race rejection, and diagnostics
  during a held lock.

Out of scope (unchanged by this change): dispatching actions, budgets, the
watchdog, the session bridge, and broker approval semantics
(`enforce-broker-mediated-approvals` mediates approvals; this change only
guarantees the receipt path never requires the held lock).

## Capabilities

### New Capabilities

(None.)

### Modified Capabilities

- `durable-plan-supervision`: adds the worktree execution lock — its
  distinction from permanent job ownership, process-identity fencing records
  (process start time and boot identity, not a bare PID), quiesced-verified
  takeover and live-owner refusal, lock-free approval/acceptance receipts,
  legacy operation without the ledger, and the contract-documentation
  coverage for all of the above.
- `plan-operator-cli`: adds the lock acquisition contract for the mutating
  commands (`run`, `reset`, `opsx-run`, and its alias `opsx-plan run-one`),
  the named contention error, the documented rejection of an ordinary run
  that would race a supervised execution, lock-free diagnostics and gate
  commands, and the operator documentation for the new behavior.
- `orchestrator-module-layout`: adds the requirement that the execution lock
  lives in a concern-named `lib/supervisor/` module that is importable
  without side effects and operable without opening the supervisor ledger,
  so legacy runs carry no backend dependency.

## Impact

- **Code:** new `lib/supervisor/lock.py` (file-lock mechanics, owner
  identity, fencing records); `lib/supervisor/ledger.py` (fencing-record
  persistence for supervised jobs, forward-only schema migration);
  `orchestrator/opsx-plan.py` (`cmd_run` acquires the lock);
  `lib/orchestrator/cmd_run_one.py` (the shared `opsx-run`/`run-one` handler
  acquires the lock, so both names are serialized);
  `lib/orchestrator/cmd_gates.py` (`cmd_reset` acquires the lock;
  `approve`/`accept` verified lock-free).
- **Docs:** `core/plan-supervision.md` (ownership vs. lock, fencing
  identity, takeover, receipt exclusion), `docs/opsx-plan-operator-workflow.md`
  (contention error and the supervised-race rejection).
- **Tests:** new `tests/supervisor/test_singleton_lock.py`; module-layout
  discipline checks extend to the new module mechanically.
- **Dependencies:** builds on the accepted supervision contract from
  `define-supervision-ledger-contract` (archived 2026-09-12). No new runtime
  dependencies; stdlib only.
- **Compatibility:** one intentional behavior change — an ordinary mutating
  run is now refused when it would race a supervised execution (documented).
  Legacy runs otherwise behave exactly as before and never require the
  ledger or a separate principal.
