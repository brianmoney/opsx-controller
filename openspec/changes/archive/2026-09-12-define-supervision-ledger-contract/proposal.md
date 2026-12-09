## Why

`opsx-plan` is a foreground, operator-driven orchestrator with no durable
supervision record: nothing records intent before side effects, survives a
restart, or fences process ownership. The durable-plan-supervision plan adds a
supervision layer on top of the existing ground truth, and every later change
in that plan (pause flag, model roles, authority boundary, broker, lock,
budgets, journal, bridge, lifecycle, watchdog, packaging) needs one accepted,
versioned storage contract to build on. This change establishes that contract
first, so the rest of the plan builds on a fixed foundation rather than
evolving ad-hoc storage.

## What Changes

- Add a stdlib-only `lib/supervisor/` runtime package (with `__init__.py`)
  defining a schema-versioned SQLite supervisor ledger holding job, action,
  incident, and protected job-policy records.
- Define the versioned protected job-policy schema: authority configuration,
  model and cheap-allowlist selection, manifest-snapshot hash, budgets,
  deadlines, and explicit operator revisions.
- Define the schema-version and forward-only journal migration mechanism,
  record identity (job id, action id, incident id, existing `run_id` linkage),
  and module-import cycle discipline across the package.
- Define the trusted-location contract: the ledger lives in external
  service-owned storage outside any writable worktree, separate from the
  authoritative JSON execution state, with repository-relative references
  stored as data.
- Document the supervision contract in `core/plan-supervision.md`:
  job/action/incident lifecycles, journal-before-side-effects, evidence
  reconciliation, ownership fields, the single-supervised-job-per-worktree
  invariant, and path semantics consistent with the isolation boundary.
- Wire the initial package into the installer package copy so intermediate
  installs work.

Out of scope: any CLI command, the pause flag, model-role resolution, the
session bridge, watchdog behavior, and any change to the existing JSON state
file.

## Capabilities

### New Capabilities

- `durable-plan-supervision`: the durable supervisor ledger and its schema
  versioning, the versioned protected job-policy schema, the supervised
  job/action/incident record model and identity, the trusted-location storage
  contract, and the journal/migration and evidence-reconciliation semantics
  every later supervision change builds on.

### Modified Capabilities

- `orchestrator-module-layout`: a new `lib/supervisor/` runtime package joins
  the installed runtime packages, subject to the same importability and
  acyclic-dependency discipline.
- `shared-orchestrator-installation`: the installer package copy SHALL deploy
  the `lib/supervisor` package so intermediate installs keep working.

The authoritative JSON execution state is explicitly untouched: the supervisor
ledger is separate storage and does not alter JSON state semantics, so
`plan-manifest-lifecycle` keeps its current contract with no delta.

## Impact

- New code: `lib/supervisor/__init__.py` plus the ledger module;
  `tests/supervisor/` test package (new, with `__init__.py`) including
  `test_ledger_contract.py`.
- New docs: `core/plan-supervision.md` (client-neutral supervision contract).
- Installer: package-copy lists gain `lib/supervisor`.
- No change to existing commands, manifest keys, JSON state handling, or
  per-adapter execution; legacy runs are unaffected.
- Validation: `python3 -m unittest discover -t . -s tests`, `node
  tests/opencode/test-opsx-usage-emitter.js`, and `openspec validate
  define-supervision-ledger-contract --strict` must pass.
