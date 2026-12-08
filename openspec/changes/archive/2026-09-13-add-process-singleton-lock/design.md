# Design: add-process-singleton-lock

## Context

See proposal.md for motivation. The load-bearing facts about the current
code:

- `lib/supervisor/ledger.py` (schema version 1) stores jobs with ownership
  fields (`owner`, `owner_principal`, `owner_host`, `owner_boot_id`) and
  enforces one active supervised job per worktree. Its migration mechanism is
  an ordered `MIGRATIONS` dict applied forward-only in one transaction, with
  the version in `PRAGMA user_version`.
- The mutating entrypoints are `cmd_run` and the `opsx-run` executable-name
  dispatch in `orchestrator/opsx-plan.py`, and `cmd_reset` in
  `lib/orchestrator/cmd_gates.py`. Gate commands (`approve`, `accept`) live
  in `cmd_gates.py` and mutate only the JSON state; diagnostics
  (`status`, `logs`, `report`, `dashboard`, `doctor`) are read-only.
- Orchestrator per-worktree state already lives under `.opsx-plan/` in the
  checkout; nothing there is lock-arbitrated today.
- The installer deploys `lib/supervisor/` wholesale (`cp -R` in
  `scripts/install-orchestrator.sh`), so a new module in the package needs
  no installer change.
- `core/plan-supervision.md` already records ownership fields and states
  that the worktree execution lock is a later change. This is that change.

## Goals / Non-Goals

**Goals:**

- One arbitration mechanism that works for both legacy ordinary runs (no
  ledger, no principal) and supervised executions (fencing persisted in the
  ledger), with the same mutual-exclusion behavior.
- Process identity that survives PID reuse and reboots, with takeover only
  after verified quiescence.
- Fail-fast contention errors; no waiting, no silent unlocking.
- The receipt path (`approve`/`accept`, future broker transactions) provably
  never touches the lock.

**Non-Goals:**

- Broker mediation of approvals (`enforce-broker-mediated-approvals`), the
  `opsx-plan supervise` surface, action dispatch, budgets, watchdog,
  session bridge.
- Cross-host locking (NFS or multi-host worktrees) — the lock is
  single-host, same as the processes it arbitrates.
- Changing the JSON execution state's schema or location.

## Decisions

### 1. Kernel-held `flock` arbitrates liveness; a JSON fencing record carries identity

The lock is two files under `.opsx-plan/` in the worktree:

- `execution.lock` — a dedicated, never-renamed inode that the holder
  `fcntl.flock(LOCK_EX)`s for the command's lifetime. The kernel releases it
  when the holder dies, so a released flock *is* verified quiescence — no
  PID heuristics needed to prove the previous worker is gone.
- `execution-lock.json` — the fencing record, written with atomic
  temp-file-then-rename: owner label, owner kind (`ordinary`/`supervised`),
  optional job id, pid, process start time, boot identity, host, acquisition
  timestamp, and a `state` (`held` while the owner holds the lock, rewritten
  to `released` before the kernel lock is released).

Splitting the files matters: renaming a record over a flock'ed path would
hand later openers a different inode and break mutual exclusion
(split-brain). With a stable lock inode, `flock` is the single source of
truth for "is anyone alive in this lock", and the record is only data.

Alternatives considered:

- **Bare PID file** — rejected by the plan: PID reuse and reboots make a
  bare PID meaningless.
- **`O_CREAT | O_EXCL` create-lock** — stale lock files after a crash force
  exactly the bare-PID staleness heuristics the plan forbids.
- **Ledger-only locking** — rejected: legacy runs must not open or require
  the supervisor ledger, so the lock cannot live only in SQLite.

### 2. Identity is (pid, process start time, boot identity); quiescence needs the kernel proof

The fencing record carries the pid, the process start time (Linux:
`/proc/<pid>/stat` field 22), and the boot identity
(`/proc/sys/kernel/random/boot_id`). A holder is treated as **live** only
when both proofs hold: the kernel-held flock is held, *and* a live process
matching the recorded identity exists. A record from a different boot is
always stale; a reused pid with a different start time never matches.

Acquisition is fail-fast:

1. Open/create `execution.lock`, `flock(LOCK_EX | LOCK_NB)`.
2. Contended → read the record (best effort; an unreadable record is an
   unknown ordinary owner) and raise the named contention error —
   `SupervisedOwnershipError` when the record marks a supervised owner,
   `LockContentionError` otherwise. Never wait.
3. Acquired → the previous owner is quiesced by kernel proof. Read the prior
   record and its `state`: a prior record with a different identity and
   `state == "held"` did not cleanly release, so record a `fenced`/`takeover`
   event naming both identities; an absent record or one with
   `state == "released"` is a normal handoff and records no `fenced`. Then
   write the new record with `state == "held"` atomically.

On release, the holder atomically rewrites `execution-lock.json` to
`state == "released"` (preserving its identity) *before* releasing the
kernel-held flock, so the next acquirer can never mistake a clean release for
a stale owner. Rewrite-then-release ordering is what makes the classification
deterministic.

On platforms without `/proc`, start time and boot id record as `null` and
liveness falls back to the flock proof alone; the record still never uses a
bare PID as proof of anything.

### 3. The acquisition set is `run`, `reset`, `run-one`/`opsx-run`, and future supervised recovery

`cmd_run`, `cmd_reset`, and `cmd_run_one` acquire the lock after plan
resolution (a bad plan still fails before any locking) and before any state
mutation, releasing via `try/finally`; process death is a backstop because the
kernel releases the flock.

`opsx-run` and `opsx-plan run-one` are documented equivalents: both dispatch
to `cmd_run_one.cmd_run_one` (`lib/orchestrator/cmd_run_one.py`), which mutates
the same state. The acquisition therefore lives **inside `cmd_run_one`**, not
at the exe-name dispatch site. Wrapping only the `opsx-run` name would leave
the identical `run-one` alias unserialized and hand an ordinary run a trivial
way to bypass exclusion. The exe-name dispatch and the `run-one` subparser
must not add a second acquisition, which would self-contend on the same inode.

`approve`, `accept`, and all diagnostics do **not** acquire the lock.
Diagnostics stay lock-free so a held lock never blinds the operator, and
supervised `run-one` mediation beyond the ordinary lock belongs to the broker
change.

### 4. Fencing persistence is an optional, supplied ledger

`lib/supervisor/lock.py` never constructs or opens a `Ledger`. Its
`acquire(...)` accepts an optional ledger handle plus job id; when supplied,
every acquisition, release, and takeover is persisted as a fencing record
against that job (used by the supervised service in later changes, and by
this change's tests). When absent — every legacy run — the lock works with
files only. This keeps `lock.py` importable and side-effect-free per the
module-layout discipline, and keeps legacy runs backend-free.

### 5. Ledger schema goes to version 2 with an insert-only `fencing_records` table

`_migrate_1_to_2` adds `fencing_records(id, job_id FK, event, owner,
pid, process_start, boot_id, host, created_at)` with events
`acquired` / `released` / `fenced`. A `fenced` row is written only when a
takeover supersedes a prior record that was not cleanly released
(`state == "held"`); a clean handoff writes `released` then `acquired` and
never `fenced`. Insert-only, written in the same
transaction discipline as existing records. The migration runs in one
transaction and preserves every existing row; a ledger newer than the code
keeps failing with `LedgerVersionError` as before. Permanent job ownership
stays on the job row — fencing records describe *executions*, never
reassign ownership.

### 6. Ordinary runs learn about supervised ownership from the record, not the ledger

A legacy run must refuse when it would race a supervised execution, but must
not need the ledger to learn that. The supervised holder writes
`owner_kind: "supervised"` (and its job id) into the fencing record, so the
contended acquirer classifies the refusal from the record alone and raises
the documented `SupervisedOwnershipError`. The single-supervised-job
invariant is additionally enforced at the lock: a supervised acquisition
that finds a live supervised record for a different job id is refused
regardless of registration state.

### 7. Receipts are asserted lock-free, with the broker contract recorded now

`approve`/`accept` keep their current JSON-state writes and take no lock.
The future broker will record receipts as ledger transactions with a
durable wake-up; this change fixes the exclusion contract in the spec and
tests it (a gate command succeeds while the lock is held), so the later
broker cannot accidentally couple receipts to the execution lock.

## Risks / Trade-offs

- [A holder forks a child that inherits the lock fd, then dies — the lock
  stays held and looks like a live owner] → Conservative and correct: the
  descendant may still be writing, so contention refuses and the error
  reports the recorded owner identity for operator triage.
- [A torn or missing fencing record (crash mid-write)] → Records are
  written temp-then-rename; a reader that finds no parseable record treats
  the owner as unknown-ordinary and still refuses on the flock proof. Only
  the error message degrades, never the exclusion.
- [Commands outside the fixed acquisition set can still race a `run`] →
  Accepted: the plan fixes the acquisition set, and the broker change mediates
  registered-job paths; `run-one`/`opsx-run` are inside the set and
  serialized.
- [Non-Linux platforms lack `/proc` identity data] → The flock proof still
  arbitrates liveness; identity fields record as null. Supervision proper
  is Linux-first per the plan, and legacy behavior elsewhere is unchanged.
- [Schema version 2 ledger meets older installed runtime] → Existing
  forward-only discipline: the older runtime fails loudly with
  `LedgerVersionError`; the maintainer reinstalls per AGENTS.md. No silent
  downgrade.
- [Lock file left behind after `kill -9`] → Harmless by construction: the
  kernel releases the flock at process death, and the next acquirer records
  a `fenced` takeover. No cleanup sweep is needed.

## Migration Plan

No data migration beyond the forward-only ledger schema bump to version 2,
which happens automatically on first open by new code. Deployment follows
the repository's normal maintainer reinstall step (`bash install.sh
--global --verify`), which redeploys `lib/supervisor/` wholesale; no
operator action and no change to existing JSON state. Rollback is a git
revert plus reinstall; a ledger already at version 2 refuses older code
loudly rather than corrupting, which is the intended fail-closed behavior.
