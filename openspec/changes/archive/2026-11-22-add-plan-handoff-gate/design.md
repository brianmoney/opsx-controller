# Design: add-plan-handoff-gate

## Context

`opsx-orchestrator` is the model-driven, plan-level conductor added in
`adapters/opencode/agents/opsx-orchestrator.md`. It reads a markdown plan,
dispatches `opsx-change-writer`, `opsx-implementer`, `opsx-review`, and
`opsx-archiver`, and records a run ledger under `.opsx-run/`.

Its current stopping conditions cover dependency order, review convergence,
red gates, dirty user-owned overlaps, plan/artifact contradictions, and an
explicit budget. They do **not** cover the transition between changes. The
archiver’s contract already says it must name a narrow archive scope and fail
closed when that scope is ambiguous, but the plan-level orchestrator passed
`STATE_FILE: none` and no implementation file set. The archiver therefore
committed only the archive move and synced specs.

The reviewer contract covers actual-diff review and structured findings, but it
does not require a case matrix for error-path taxonomy, cache-key validation,
maximum response size, or next-phase compatibility. A passing review can
therefore coexist with an uncommitted implementation and untested boundary
defects.

## Goals / Non-Goals

**Goals:**

- Make `handoff_ready` a first-class, machine-checked condition between
  changes.
- Give the orchestrator a bounded repair loop: audit → scoped hygiene → re-audit.
- Keep the audit independent and read-only; keep repair scoped and auditable.
- Make archive-only completion impossible to mistake for a committed baseline.
- Increase the chance that the next change starts from a reproducible `HEAD`.

**Non-Goals:**

- Replacing `opsx-plan` direct dispatch or `/opsx-ship`.
- Automatically merging, pushing, or opening pull requests.
- Re-reviewing the entire codebase on every change.
- Allowing the auditor or hygiene writer to invent scope, rewrite history, or
  touch user-owned files.

## Decisions

### D1. The gate belongs to the orchestrator, not the reviewer

A reviewer is read-only and scoped to the change. It can report that source is
uncommitted, but it cannot commit, ignore run state, or repair scripts. The
orchestrator must own the transition and dispatch the repair.

### D2. Separate audit from repair

- `opsx-integration-auditor` is fresh, read-only, and adversarial. It answers
  one question: “Can the next change start reproducibly from `HEAD`?”
- `opsx-repo-hygiene` is a writer with a narrow, explicit scope. It commits the
  accepted implementation and plan, adds run-state ignores, and repairs
  handoff-blocking scripts/evidence. It must not change behavior to make an
  audit pass.

This keeps the audit independent and makes the repair auditable. The hygiene
writer may commit accepted source and repair handoff plumbing, but it may not
change product behavior or silently close a code-review finding; code defects
need a reviewed change.

### D3. Handoff-ready criteria

The auditor SHALL return `handoff_ready: true` only when all of these hold:

1. `git status --porcelain` contains only explicitly allowed user-owned paths
   or ignored paths.
2. Every path in the accepted source manifest exists at `HEAD` with the same
   content, or the audit records a precise, operator-approved exception.
3. The plan the next change will read exists at `HEAD` at the expected path.
4. The archive commit contains the implementation paths, or the run records an
   explicit operator waiver that also blocks continuation.
5. `.opsx-run/` is ignored or outside the repository.
6. Committed evidence manifests verify at `HEAD`; dead pre-archive paths are
   reported as unqualified evidence, not silently accepted.
7. Perf/evidence scripts run from `HEAD` and do not recreate archived change
   directories.
8. The next change’s required intake artifacts exist (for example its proposal
   and required dependencies) and no active-change slug collision exists.
9. The branch is committed and has an upstream, or a recorded no-push waiver.
10. A fresh checkout can run the change’s focused tests and
    `openspec validate --all --strict`, or the audit records exactly why the
    check is unqualified.

The exact command set may evolve; the principle is “reproducible from `HEAD`,”
not “the working tree happens to pass.”

### D4. Archive scope must include implementation

`opsx-archiver` already fails closed on an ambiguous archive scope. This change
makes the plan-level orchestrator supply the implementation set explicitly and
makes the archiver refuse an archive-only commit when tracked or untracked
source differs from `HEAD`. An archive-only result is a `handoff_ready: false`
state, never completion.

When an operator explicitly chooses archive-only, the orchestrator records the
waiver in the ledger and stops before the next change. The operator must then
grant new authority to commit and continue.

### D5. Reserve cleanup budget

Review loops must not consume the entire dispatch budget. The orchestrator
SHALL reserve at least three dispatches per change for integration audit,
hygiene repair, and re-audit. A review cap is not sufficient; the budget must
also reserve the handoff work that follows it.

### D6. Adversarial review coverage

The plan-level reviewer prompt SHALL include a case matrix derived from the
change’s surfaces:

- expected read errors: permission denied, unreadable file, malformed persisted
  state, missing state → 200 `unavailable` vs 400/404/500;
- invalid parameters and cache-key collisions (valid default vs invalid value);
- maximum allowed page/response size, not just the default;
- concurrent cache, single-flight, stale-while-revalidate, and no-write/no-
  subprocess invariants;
- next-phase compatibility: files the next change will modify and contracts it
  will rely on.

The reviewer SHALL report each case as `covered`, `not-applicable`, or
`not-covered` with evidence. A review that only re-runs the writer’s tests does
not satisfy this requirement.

### D7. Compatibility

Existing single-change `/opsx-ship` and `opsx-plan` direct dispatch are
unchanged. The new gate applies to the plan-level `opsx-orchestrator` path.
The two new agents are OpenCode-first; porting them to other adapters is a
follow-up once their contracts stabilize.
