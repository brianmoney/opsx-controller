# Design: add-acceptance-review-stage

## Context

See proposal.md — Why for motivation. The load-bearing current state:

- The supervised run loop lives in `orchestrator/opsx-plan.py`
  (`_run_direct_change_loop_inner`), not in `lib/orchestrator/supervision.py`.
  It hardcodes the stage set `{"implement", "review", "archive"}`
  (`orchestrator/opsx-plan.py:2782`), dispatches a stage through
  `supervised_gated_reserve` → `journal_dispatch.gated_dispatch`
  (`lib/orchestrator/journal_dispatch.py:847`), and applies results with
  `apply_implement_result`, `apply_review_result`
  (`orchestrator/opsx-plan.py:1612`), and `apply_archive_result`.
  `apply_review_result` moves a `pass` straight to `r["phase"]="archive"`.
- Per-change state (`lib/orchestrator/state.py:66-92`,
  `new_change_record`) has no acceptance field; `last_review` holds the
  implementation verdict only.
- A stage's dispatch is generic: `journal_dispatch.reserve_for_dispatch`
  records an action with `kind=stage` and resolves the role/model with
  `telemetry.resolve_stage_role(stage, ...)`, which already maps
  `acceptance → acceptance_reviewer`, `fix → fixer`, `verify → verifier`
  (`lib/orchestrator/telemetry.py:376-399`,
  `lib/supervisor/model_policy.py:54-63`). `agent_contracts.SUPERVISED_ROLE_AGENTS`
  already maps `acceptance_reviewer → opsx-acceptance-reviewer`
  (`lib/supervisor/agent_contracts.py:205-231`), and the agent file exists
  (`adapters/opencode/agents/opsx-acceptance-reviewer.md`) with the
  `accept|fix|escalate` output contract.
- Adapter stage invocations are strings in
  `base.ADAPTER_DEFAULTS[<adapter>]` (`lib/orchestrator/base.py:53`), read as
  `cfg[f"{stage}_invoke"]`; only implement/review/archive exist.
- Existing ground truth for creation is
  `groundtruth.verify_change_created` (`lib/orchestrator/groundtruth.py:122`)
  running `cfg["created_check"]` (default `openspec validate <change>
  --strict`); `groundtruth.change_dir` resolves the active or dated change
  directory, and `state.change_context_paths` enumerates a change's files.
- `lib/supervisor/ledger.py` is at `CURRENT_SCHEMA_VERSION = 6` with a
  forward-only `MIGRATIONS` map (`lib/supervisor/ledger.py:585`); approval
  checkpoint binding is `broker.material_hash(change_id, gate_fields,
  snapshot_hash, policy_revision)` (`lib/supervisor/broker.py:361`), a
  distinct concern from a per-change artifact revision.
- The repair contract already exists:
  `agent_contracts.repair_consumable` / `assert_repair_consumable`
  (`lib/supervisor/agent_contracts.py:699,840`) require an independent
  verifier verdict before a repair is consumed, and are enforced at
  `journal_dispatch.assert_repair_gate` (`lib/orchestrator/journal_dispatch.py:360`).

## Goals / Non-Goals

**Goals:**

- Insert a distinct acceptance stage between an implementation-review `pass`
  and archive, reusing the existing gated dispatch boundary rather than a new
  DAG, stage machine, or scheduler.
- Make the acceptance verdict a function of an exact, reproducible artifact
  revision, and make a stale verdict provably not satisfy the stage.
- Route the three outcomes (`accept`, `fix`, `escalate`) so mechanical repair
  stays cheap and hard judgments return to the primary.
- Keep acceptance strictly separate from approval authority and from the
  implementation review gate.

**Non-Goals:**

- Replacing or reinterpreting the implementation review gate, its zero-finding
  rule, or its findings; changing non-supervised runs; budget policy; broader
  incident recovery; watchdog; service packaging.
- A stage worker `acceptance` for adapters that do not support it: OpenCode is
  first, other adapters remain on the direct path and fail closed.

## Decisions

### D1. Acceptance is a stage in the existing run loop, dispatched through the journal

Add `"acceptance"` to the loop's stage vocabulary and dispatch it with the
existing `invoke_direct_stage` + `supervised_gated_reserve` path, adding an
`acceptance_invoke` template to `ADAPTER_DEFAULTS`. This reuses lock,
authority, model-policy, budget, repair, and stop gates unchanged and requires
no change to `journal_dispatch` beyond what already accepts an arbitrary stage
`kind`. `apply_acceptance_result` parses the reviewer's JSON with the existing
`parse_stage_json` helper and advances `r["phase"]` to `"archive"` only on
`accept`.

*Alternatives considered:* a separate acceptance runner outside the run engine
(rejected: it duplicates dispatch, budget, and gate policy and creates a second
authority); a job-state transition (rejected: acceptance is per change, not
per job, and the job state machine is fixed).

### D2. Acceptance verdicts live in their own ledger table, not in `last_review`

Add a forward-only v6 → v7 migration with an `acceptance_reviews` table
(job, change, outcome, artifact revision, reviewed artifact set, reason,
fix prompt, dispatch action id, session id, created-check evidence, created
at). Recording reads back the latest verdict for `(job, change)` and compares
revisions. `last_review` and the implementation review's history are never
mutated by acceptance.

*Alternatives considered:* reuse the `evidence` table with an
`acceptance_verdict` kind (rejected: staleness queries and the outcome enum
are first-class enough to warrant columns and an index, and the review
requirement needs an atomic record); store the verdict in the JSON projection
(rejected: the ledger is the authority for a registered job, and the JSON is
only a projection).

### D3. Artifact revision identity is its own canonical hash

Define `acceptance.artifact_revision(...)` in a new stdlib-only
`lib/supervisor/acceptance.py` that hashes a canonical JSON structure over:
the protected manifest snapshot hash, the change's dependency edges
(`depends_on`), the authored artifacts (proposal, design, tasks; missing files
hashed as absent), the spec deltas' delta identity (operation + requirement
name, path-relative), the referenced canonical spec paths under
`openspec/specs/`, and the tracked change-file diffs. This is deliberately
separate from `broker.material_hash`, which covers only gate fields plus the
manifest snapshot and policy revision. The created-change check runs first and
the revision is captured immediately after it, then recomputed before the
service records an `accept`; a mismatch marks the verdict stale.

*Alternatives considered:* reuse `broker.material_hash` (rejected: it exists to
invalidate approvals on gate-field changes, not to fingerprint a change's
authored artifacts; conflating them would couple two authorities); hash the
whole repository (rejected: unrelated tracked edits would invalidate a valid
verdict and make the stage flaky).

### D4. Acceptance runs before archive, not after

Archive is the irreversible step and moves the change into the dated archive
directory, after which the active change directory and its created-change
check no longer apply. Acceptance therefore runs on the active change between
review `pass` and archive. The existing post-archive revalidation path
(`_archive_revalidation_failed`) still handles archive-time failures and is
untouched.

*Alternatives considered:* acceptance after archive (rejected: the artifact
set and the created-change check are defined against the active change, and
archive should only ever follow a satisfied acceptance).

### D5. `fix` reuses the existing repair path and is bounded by the round budget

A `fix` verdict carries the defect and the check that must pass. The engine
dispatches the `fixer` role, then relies on the existing repair gate
(`agent_contracts.repair_consumable` via `journal_dispatch.assert_repair_gate`)
to require an independent `verifier` verdict on the real diff before any
repair is consumed, then recomputes the artifact revision and re-runs
acceptance. A fix that never reaches `accept` is bounded by the change's
existing `round`/`max_rounds` and fails with a reason naming the defect. No
new repair machinery or budget is introduced.

*Alternatives considered:* route `fix` to the implementation `implement` stage
(rejected: the plan distinguishes a cheap mechanical fixer from re-implementation
and requires the independent verifier); a separate fix retry counter (rejected:
the change round budget already bounds repair loops and the incident-recovery
change owns durable attempt accounting).

### D6. `escalate` returns the judgment to the primary and blocks archive

An `escalate` verdict is recorded as unresolved blocking state and surfaced to
the primary session through the existing service-tool/primary linkage; the
change does not advance to archive while unresolved. There is no default to
`accept` or `fix`. Resolving the escalation is a primary action, after which a
fresh acceptance runs.

*Alternatives considered:* have the acceptance reviewer decide hard cases
(rejected: the agent contract forbids it and the plan requires hard judgments
to return to the primary); auto-`fix` on `escalate` (rejected: silently
reinterpreting a hard judgment is exactly the fallback the plan forbids).

### D7. Acceptance is not an approval authority

Acceptance records a stage verdict only. It cannot write a broker receipt,
release a `pause_before` / `pause_before_human_only` gate, or satisfy the
operator `acceptance` receipt for an orchestrator-created change. The stage's
only progression effect is to allow the loop to proceed from review to
archive; every gate that exists today is unchanged.

*Alternatives considered:* let `accept` satisfy the created-change acceptance
(rejected: that receipt is operator-only by the authority contract, and
acceptance is worker-domain output); treat `accept` as an approval receipt
(rejected: violates the "acceptance never releases a human gate" contract).

### D8. The created-change check is re-run at acceptance, on the reviewed revision

`groundtruth.verify_change_created` already implements the configured
`created_check` and the additive-authoring invariant, but it currently runs at
create time and at reconcile. Acceptance re-runs it at the start of an attempt
and captures the revision immediately after, so the accepted verdict binds to
content that passed validation at the moment of review. A failure blocks with
the recorded reason.

*Alternatives considered:* rely on the create-time check alone (rejected: a
worker could change artifacts after the check; capturing and re-checking at
acceptance is what makes the revision binding meaningful).

## Risks / Trade-offs

- A worker edits artifacts mid-review so the verdict is stale → the engine
  recomputes the revision before recording `accept` and rejects a mismatch,
  and the fresh re-run is bounded by the round budget.
- The artifact revision is too sensitive (formatting/ordering churn), causing
  needless re-reviews → canonicalize the hashed inputs and hash only the
  defined artifact set, not the whole repository.
- The acceptance stage duplicates the implementation reviewer's work → its
  scope is the real artifact set and delta/dependency identity, its outcome
  vocabulary is `accept|fix|escalate`, and its state is kept in a separate
  ledger record; the review gate and `last_review` are untouched.
- `fix` loops on a persisting defect → bounded by the change round budget and
  fails with a named reason; durable attempt accounting remains the
  incident-recovery change's job.
- An `escalate` stalls a run → it is recorded blocking state surfaced to the
  primary/operator rather than a silent hang, consistent with the lifecycle's
  human-wait discipline.
- OpenCode-only invocation support widens the gap with other adapters → the
  acceptance stage is supervised-only and other adapters stay on the direct
  path; an unconfigured `acceptance_invoke` fails closed rather than skipping
  the stage.

## Migration Plan

1. Land `lib/supervisor/acceptance.py`, the ledger v6 → v7 migration, the
   run-loop stage and its config, and the tests.
2. Maintainer reinstalls the runtime: `bash install.sh --global --verify`
   (required — the installed `lib/supervisor` and `lib/orchestrator` packages
   are what actually run).
3. Existing v6 ledgers migrate forward on first open; no records are rewritten
   beyond the migration transaction, and no acceptance row exists until a
   supervised change reaches the stage.
4. Rollback: legacy and non-supervised runs never enter the acceptance stage.
   A ledger migrated to v7 is refused by older code with the named
   forward-only error, the documented posture rather than silent corruption.

## Open Questions

None that change the specs. The exact ledger column layout and the JSON field
names for `r["acceptance"]` are implementation details settled against the test
assertions; the observability change later owns report/dashboard projections.
