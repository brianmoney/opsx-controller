# Tasks: add-process-singleton-lock

## 1. Ledger fencing persistence (schema v2)

- [x] 1.1 In `lib/supervisor/ledger.py` add `_migrate_1_to_2` creating the
  insert-only `fencing_records` table (`id`, `job_id` FK, `event`, `owner`,
  `pid`, `process_start`, `boot_id`, `host`, `created_at`) with events
  `acquired` / `released` / `fenced`; bump `CURRENT_SCHEMA_VERSION` to 2 and
  register the migration in `MIGRATIONS`
- [x] 1.2 Add `Ledger.record_fencing(...)` and `Ledger.list_fencing(job_id)`
  following the module's existing transaction and error discipline; fencing
  records describe executions only and never reassign job ownership

## 2. Execution lock module (`lib/supervisor/lock.py`)

- [x] 2.1 Create the module skeleton following the supervisor-package
  discipline (stdlib only, concern-named, no runtime-package imports beyond
  module-object reference to `lib.supervisor.ledger`), with named errors
  `LockError`, `LockContentionError`, and `SupervisedOwnershipError`
- [x] 2.2 Add process-identity helpers: boot identity from
  `/proc/sys/kernel/random/boot_id`, process start time from
  `/proc/<pid>/stat` field 22, both recording `None` where the platform
  lacks them; a bare PID is never used as proof of liveness or ownership
- [x] 2.3 Implement fencing-record persistence at
  `.opsx-plan/execution-lock.json`: atomic temp-file-then-rename writes and
  tolerant reads (missing or unparseable record → unknown ordinary owner);
  the record carries a `state` field, `held` while the owner holds the lock
  and rewritten to `released` (identity preserved) before the flock is
  released
- [x] 2.4 Implement `acquire(worktree, *, owner, owner_kind="ordinary",
  job_id=None, ledger=None)` as a context manager: open/create the stable
  `.opsx-plan/execution.lock` inode, `flock(LOCK_EX | LOCK_NB)`; on
  contention classify from the record and raise `SupervisedOwnershipError`
  for a supervised holder, `LockContentionError` otherwise; on acquisition
  record a `fenced` event only for a differing prior identity whose record is
  still `held` and whose identity is quiesced (no `fenced` for an absent,
  `released`, or still-live prior record), write the new `held` record, and
  on exit rewrite it `released` before releasing (`released` event); a
  failure to rewrite the record or persist the release event is surfaced
  after the flock and descriptor are released, never suppressed
- [x] 2.5 Enforce identity semantics: a holder is live while a process
  matching (pid, start time, boot identity) exists, whether or not the flock
  is still held; a record from a different boot is always stale; refuse
  takeover while any matching live identity remains (for every owner kind);
  refuse a supervised acquisition that finds a live supervised record for a
  different job id; persist every acquire/release/fence event through the
  supplied ledger handle, constructing none when it is absent

## 3. CLI wiring

- [x] 3.1 Wrap `cmd_run` in `orchestrator/opsx-plan.py` with the lock
  context after plan resolution and before the first state mutation; map
  the named lock errors to an error message and non-zero exit, and release
  on every exit path including the SIGINT handler
- [x] 3.2 Wrap `cmd_reset` in `lib/orchestrator/cmd_gates.py` the same way
- [x] 3.3 Wrap `cmd_run_one` in `lib/orchestrator/cmd_run_one.py` (the shared
  handler behind both the `opsx-run` executable and `opsx-plan run-one`)
  with the lock context after config resolution and before the first state
  mutation, so both names are serialized; do not add a second acquisition in
  the exe-name dispatch or the `run-one` subparser
- [x] 3.4 Confirm `approve`, `accept`, `status`, `logs`, `report`,
  `dashboard`, and `doctor` acquire no lock (no code change expected);
  cover with tests in 5.5

## 4. Documentation

- [x] 4.1 Extend `core/plan-supervision.md`: add the worktree-execution-lock
  section (ownership-vs-lock distinction, fencing-record identity
  semantics, quiesced-verified takeover, receipt exclusion) and update the
  "Ownership fields" closing note that calls the lock a later change
- [x] 4.2 Document the lock in `docs/opsx-plan-operator-workflow.md`: which
  commands acquire it, the named lock-contention error, the documented
  supervised-ownership refusal, and that diagnostics and gate commands run
  without it

## 5. Tests (`tests/supervisor/test_singleton_lock.py`)

- [x] 5.1 Mutual exclusion: an in-process held flock blocks a second module
  acquisition with `LockContentionError`, and blocks a real subprocess
  `opsx-plan reset` with the named error and no state mutation; the
  `opsx-run` and `opsx-plan run-one` names of the single-change handler both
  contend with a held lock and with each other, and the exe-name dispatch
  adds no second acquisition
- [x] 5.2 Takeover: killing a real subprocess holder allows acquisition and
  records a `fenced` event naming both identities, while a clean release is
  recorded `released` then `acquired` with no `fenced`; a live owner makes
  takeover fail with a named error; a live recorded identity whose flock has
  been released by a subprocess that remains alive also refuses takeover with
  a named error for both ordinary and supervised owners
- [x] 5.3 Identity semantics: a record with a reused PID and mismatched
  start time is not treated as live; a record from a previous boot is
  stale; a hand-crafted record claiming a live identity while the flock is
  free refuses takeover when the identity differs from the acquirer (kernel
  proof and identity quiescence are both required)
- [x] 5.4 Ledger persistence: a supervised acquisition persists fencing
  records that survive a ledger reopen, and a version-1 ledger migrates to
  version 2 preserving all existing records
- [x] 5.5 Lock-free receipts and diagnostics: with the lock held,
  `opsx-plan approve` succeeds on a fixture plan with an awaiting-approval
  change (reuse the `tests/orchestrator/test_cmd_gates.py` fixture style),
  and `status` plus other cheap diagnostics run to completion
- [x] 5.6 Legacy compatibility: an ordinary mutating command works with no
  ledger reachable; a held supervised-marked lock makes it fail with the
  documented named error; it succeeds again after release
- [x] 5.7 Release durability: a lock whose released-record write fails and a
  supervised lock whose `released` ledger event fails both still release the
  flock and descriptor, and each surfaces a named release failure instead of
  silently succeeding

## 6. Validation

- [x] 6.1 Run `python3 -m unittest discover -t . -s tests` from the
  repository root — all tests pass, including the existing supervisor
  module-layout checks against the new module
- [x] 6.2 Run `node tests/opencode/test-opsx-usage-emitter.js` — passes
- [x] 6.3 Run `openspec validate add-process-singleton-lock --strict` —
  passes
