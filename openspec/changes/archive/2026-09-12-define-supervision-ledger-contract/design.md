## Context

See proposal.md — Why. `opsx-plan` persists per-run execution state as JSON
files under `.opsx-plan/` inside the working repository. That is correct for
the existing operator-driven model, but the durable-plan-supervision plan
needs storage with properties JSON-in-worktree cannot provide: transactional
multi-record writes, crash recovery, forward-only schema evolution, and a
location model processes cannot edit. This change defines that storage and
its contract only; nothing reads it at runtime yet beyond its own tests.

Constraints that shape the approach:

- Stdlib-only Python: the runtime packages under `lib/` have no third-party
  dependencies, and the validation baseline runs without a virtualenv.
- The ledger must be openable from both the repository checkout and the
  installed runtime (`~/.local/lib/opsx-controller/lib`), resolved through
  the same `sys.path` mechanism as the other `lib/` packages.
- The existing JSON execution state remains authoritative for phase
  progression; the ledger is additive and must not disturb legacy runs.
- Intermediate installs must work while later supervision changes land, so
  the installer deploys the package from this change forward.

## Goals / Non-Goals

**Goals:**

- A `lib/supervisor/` package whose ledger can create, reopen, migrate, and
  crash-recover a schema-versioned SQLite database holding job, action,
  incident, and protected job-policy records.
- A versioned protected job-policy record with explicit, monotonic operator
  revisions and no silent mutation, fallback, or inheritance.
- A trusted-location rule that refuses ledger paths inside the repository or
  any writable worktree, evaluated on canonicalized paths.
- Journal semantics: intent committed before side effects, uncertain
  outcomes reconciled from evidence, no exactly-once claims.
- The client-neutral contract reference at `core/plan-supervision.md`.
- Installer deployment of the package via the shared copy step.

**Non-Goals:**

- Any CLI command, subcommand, or manifest key (including
  `pause_before_human_only`).
- Model-role resolution, the session bridge, the broker, the watchdog,
  budgets enforcement, and `opsx-plan doctor` changes — all later changes.
- Any change to the JSON execution state or to legacy run behavior.
- Concurrency arbitration between mutating processes (the worktree execution
  lock is a later change; the ledger only provides transactional writes).

## Decisions

### SQLite via the stdlib `sqlite3` module

Chosen over appending to JSON/JSONL files and over an external database
server. SQLite gives atomic multi-record transactions, crash recovery, and
schema migration hooks with zero new dependencies, matching the stdlib-only
constraint. JSONL was rejected because intent-before-side-effect journaling
needs atomic single-row commits plus efficient indexed lookup by job id,
action id, and `run_id`; an external server was rejected because it adds a
provisioning dependency to a package that intermediate installs must carry.

The database opens in WAL mode with a busy timeout, so a future watchdog
process can read while a writer holds a short transaction.

### Schema versioning through `PRAGMA user_version` with forward-only migrations

The schema version is stored in the database itself (`user_version`), not in
a sidecar file, so the version can never drift from the data. Opening logic:
version older than current → run ordered migrations inside a single
transaction; equal → open; newer → raise a named `SchemaVersionError`
without touching the file. Forward-only keeps older data readable by newer
code and fails loudly instead of silently corrupting when downgraded code
meets a newer ledger. Migrations are additive (new tables/columns) so a
mid-plan reinstall never strands an existing ledger.

### A distinct `lib/supervisor/` package, not new `lib/orchestrator/` modules

Supervision storage is a separate concern with its own trust boundary
(trusted location, protected policy) that later changes (broker, watchdog,
service) build on independently of the orchestrator's command handlers.
Keeping it out of `lib/orchestrator/` avoids implying the entrypoint owns it
and keeps the module-layout contract's per-command extraction story intact.
The package imports only the standard library — no `lib.orchestrator`
imports — so it is acyclic by construction, and the mechanical cycle check
asserts exactly that.

### One protected policy record per job with explicit revisions

The policy (authority configuration, model and inexpensive-allowlist
selection, manifest-snapshot hash, budgets, deadlines) is stored as a
versioned row per job with a `policy_version` (schema of the policy payload)
and a monotonically increasing `revision` (operator intent). Updates require
`revision = previous + 1`; any other write is rejected. Revisions are kept
rather than overwritten so approval binding in later changes can reference
the exact revision an approval was bound to. The manifest-snapshot hash
makes a silently edited manifest detectable at revalidation time.

### Identity: generated ids per record kind, `run_id` stored as a link

Job, action, and incident ids are generated at insert time (time-sortable
random ids from `uuid4` hex, sortable by insertion rowid) and never reused.
The existing plan-run `run_id` is stored as a plain column on job and action
rows — a link, not a foreign key — because the JSON run state owns run
identity and the ledger must not couple its lifecycle to JSON files.

### Trusted location by canonical path exclusion, repository references as data

The ledger path is configured explicitly (defaulting to a service-owned
directory outside the repo, e.g. under the opsx-controller runtime state
home). Before creation, the candidate path and the repository root are both
canonicalized with symlink resolution; if the candidate is the repository
root or any descendant — including through symlinks or `..` spellings —
creation fails with a named `TrustedLocationError`. Positive allowlisting of
one service directory was considered and rejected as too rigid for tests and
for later per-host provisioning; exclusion of the writable worktree is the
invariant the trust boundary actually needs.

Records that point back into the repo (manifest snapshot path, worktree
path) store the repository root once and repository-relative paths per
record, so moving a checkout does not orphan ledger rows.

### Journal states: intent → dispatched → (uncertain | reconciled | failed)

Each action begins with an intent row committed in its own transaction
before any side effect. The dispatch record (action id, owning job, and —
in later changes — session and process identity) is a second transaction.
An outcome that cannot be confirmed is marked `uncertain`; uncertain actions
block completion, failure, dispatch, and replay until an evidence row
reconciles them, so uncertainty cannot be laundered into a terminal state.
`completed` and `failed` are terminal and are never dispatched or replayed.
The model explicitly records evidence and deduplicates on replay instead of
leasing, because a lease cannot prove an external effect did not happen.

### Installer: extend the shared copy step, no doctor change yet

`scripts/install-orchestrator.sh` wipes and recopies `runtime_dir/lib`, so
adding one `cp -R "$repo_root/lib/supervisor"` line makes every adapter and
the universal installer deploy the package, and repeated installs stay
idempotent for free. `opsx-plan doctor` is deliberately untouched: staleness
detection for supervisor modules arrives with the changes that make the
package load-bearing (model roles, service packaging), and flagging a
not-yet-imported package as stale now would force reinstalls with no
functional benefit.

## Risks / Trade-offs

- SQLite write contention between a future watchdog and a supervised run →
  WAL mode plus busy timeout now; the process-singleton lock change later
  serializes mutating writers, and ledger transactions are kept short.
- Forward-only migration means a host that downgrades its installed runtime
  cannot open a newer ledger → the named `SchemaVersionError` instructs the
  operator to reinstall the matching runtime; schemas evolve additively to
  minimize how often this can trigger.
- Path-exclusion checks can be bypassed by a mount namespace or bind mount
  that aliases the repo → accepted: the isolation backend change owns the
  principal-level boundary; canonicalization covers symlinks and relative
  spellings, which are the realistic accident cases.
- Deploying an as-yet-unimported package slightly grows every install →
  negligible size, and it is exactly what keeps intermediate installs
  working while stacked supervision changes land.
- Keeping every policy revision grows the ledger → revisions are small rows
  and operator-paced; retention/compaction policy is deferred to the
  observability change if it ever matters.

## Migration Plan

No existing data migrates: the ledger is new storage and legacy runs never
open it. Rollout is: land the package and tests, then any global install
deploys it. Rollback is removing the package and the installer copy line; a
ledger already created at a trusted location is inert data outside the
worktree and can be deleted by the operator.

## Open Questions

- The concrete default trusted directory per OS user (e.g.
  `~/.local/share/opsx-controller/supervisor/` vs. a runtime-state home) is
  finalized with the service-packaging change; this change only requires
  that the default is outside the repository and that the exclusion check
  enforces the invariant.
- Whether policy payload fields live in columns or a versioned JSON blob can
  be settled at implementation time; the contract fixes only versioning,
  explicit revisions, and the enumerated field set.
