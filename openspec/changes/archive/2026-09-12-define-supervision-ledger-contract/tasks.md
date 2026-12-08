## 1. Supervisor package skeleton

- [x] 1.1 Create `lib/supervisor/__init__.py` exposing the public ledger surface, and `lib/supervisor/ledger.py` with the module skeleton (stdlib `sqlite3` only, importable as `lib.supervisor.ledger` without the CLI and without touching `.opsx-plan/`)
- [x] 1.2 Create the `tests/supervisor/` test package with `__init__.py` so unittest discovery collects it

## 2. Ledger core

- [x] 2.1 Implement ledger open-or-create: single SQLite file, `PRAGMA journal_mode=WAL`, `PRAGMA foreign_keys=ON`, schema bootstrap at version 1, and the schema version recorded in `PRAGMA user_version`
- [x] 2.2 Implement the v1 schema: `jobs` (integer id, worktree reference, ownership identity fields, lifecycle state), `actions` (integer id, `job_id` FK, `run_id` linkage column, journal state), `incidents` (integer id, `job_id` FK), and the protected `job_policies` table (authority configuration, model and inexpensive-allowlist selection, manifest-snapshot hash, budgets, deadlines, policy-schema version, monotonically increasing operator revision, current-revision marker; insert-only revisions, no in-place update)
- [x] 2.3 Implement forward-only migrations: ordered `migrate_N_to_N+1` steps applied in one transaction when `user_version < CURRENT`, and a named `LedgerVersionError` raised without modifying the file when `user_version > CURRENT`
- [x] 2.4 Implement transactional writes so an interrupted multi-statement write leaves no partial record on reopen
- [x] 2.5 Implement the trusted-location open-time rule: canonicalize the requested path with symlink resolution and raise a named `TrustedLocationError` when it resolves inside a repository worktree (walk up for `.git`) or under `.opsx-plan/`; store repository references as repository-relative data with the repository root recorded separately
- [x] 2.6 Implement the journal state machine on actions: intent committed in its own transaction before any side effect, a transactional dispatch record carrying action id and owning job, explicit `uncertain` marking when an outcome cannot be confirmed, and evidence rows that reconcile an uncertain action before it can be completed or replayed (no exactly-once claims; deduplicate and re-observe before replay)

## 3. Ledger contract tests

- [x] 3.1 In `tests/supervisor/test_ledger_contract.py`, assert create, write, close, and reopen preserves job, action, incident, and policy records with stable integer identifiers and intact `job_id` references
- [x] 3.2 Assert the recorded schema version matches the runtime's current version, that an older-version ledger migrates forward preserving records, that a newer-version ledger raises `LedgerVersionError` unmodified, and that the persisted job policy carries its policy-schema version
- [x] 3.3 Assert an interrupted write (simulated mid-transaction failure) recovers cleanly with no partial record visible on reopen
- [x] 3.4 Assert the trusted-location rule rejects a repo-internal writable path and a `.opsx-plan/` path with `TrustedLocationError` while creating nothing, and that repository references are stored relatively
- [x] 3.5 Assert policy revisions: initial revision recorded with all required fields, a change inserts a new revision superseding the prior one, and the prior revision remains retrievable
- [x] 3.6 Assert the single-supervised-job-per-worktree invariant: a second registration for the same worktree fails with a named error and leaves the existing job unchanged
- [x] 3.7 Assert `run_id` linkage is stored as data distinct from the job/action identifiers
- [x] 3.8 Assert journal ordering: an action intent is durable in a reopened ledger after a simulated interruption between intent and side effect, and an `uncertain` action cannot be completed or replayed until reconciling evidence is recorded
- [x] 3.9 Add a mechanical import-cycle check for `lib/supervisor/` (acyclic inter-module graph, no imports of other runtime packages), mirroring the orchestrator layout check

## 4. Contract documentation

- [x] 4.1 Author `core/plan-supervision.md` covering the job, action, and incident lifecycles; journal-before-side-effects ordering; evidence reconciliation in place of exactly-once claims; ownership fields; the single-supervised-job-per-worktree invariant; trusted-location path semantics consistent with the isolation boundary (including that OS-principal enforcement arrives with the later authority-boundary change); and the separation from the authoritative JSON execution state; register the new document in `core/README.md`

## 5. Installer wiring and validation

- [x] 5.1 Add `lib/supervisor` to the runtime package copy in `scripts/install-orchestrator.sh` alongside the existing `cp -R` lines, and verify a temporary installer sandbox deploys the package with its `__init__.py`
- [x] 5.2 Run `python3 -m unittest discover -t . -s tests` and `node tests/opencode/test-opsx-usage-emitter.js` from the repository root; both pass
- [x] 5.3 Run `openspec validate define-supervision-ledger-contract --strict`; it passes
