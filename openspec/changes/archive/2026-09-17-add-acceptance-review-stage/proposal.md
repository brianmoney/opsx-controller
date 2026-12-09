# Proposal: add-acceptance-review-stage

## Why

The supervised lifecycle is live (`add-supervised-plan-lifecycle`), and the
supervised `acceptance_reviewer`, `fixer`, and `verifier` roles, agents, and
model pins are installed and enforced (`register-supervised-model-roles`,
`enforce-supervised-agent-contracts`) — but nothing dispatches them. The run
loop still advances straight from an implementation-review `pass` to archive,
where the existing reviewer judges the diff under a strict zero-finding gate
and never independently checks whether the delivered change actually satisfies
its accepted intent against the real artifact set: the accepted plan and its
dependency edges, the proposal, design, tasks, the spec deltas with their
`ADDED`/`MODIFIED` identity, and the canonical specs. An artifact-level defect
— a delta that renames the wrong requirement, a missing design, a broken
dependency edge — can therefore reach an irreversible archive. This change adds
that distinct, revision-bound acceptance stage so hard judgments return to the
primary and mechanical defects are repaired by the cheap fixer.

## What Changes

- Add a supervised **acceptance stage** to the existing run loop, inserted
  after an implementation-review `pass` and before archive. It dispatches the
  job policy's pinned `acceptance_reviewer` role through the existing gated
  journal boundary and returns exactly one of `accept`, `fix`, or `escalate`.
  No new DAG or stage machine is introduced; the implement/review/archive loop
  and its gates remain the progression authority.
- Define and capture an **acceptance artifact revision** over the protected
  canonical plan manifest snapshot and its dependency edges, the change's
  authored artifacts (proposal, design, tasks), its spec deltas with their
  delta identity (operation plus requirement name), the referenced canonical
  specs, and the tracked change diff. The reviewer's verdict is recorded
  against that revision; a verdict whose revision differs from the artifacts
  under review is stale and does not satisfy the stage.
- Keep acceptance revision binding **separate from approval checkpoint
  binding**: the acceptance revision is its own content hash, not the broker's
  material gate hash. An approval receipt and an acceptance verdict are
  distinct authorities.
- Re-run the change's **created-change check** (`openspec validate <change>
  --strict` by default) and capture the artifact revision immediately, before
  the service records `accept`, so a verdict binds to validated content; a
  failing check blocks the stage with its recorded reason.
- Route a `fix` outcome to the job's pinned cheap **`fixer`**, require the
  independent **`verifier`** to validate the real diff before the repair is
  consumed (per the existing repair contract), then run a fresh acceptance over
  the new revision — bounded by the change's existing round budget.
- Route an `escalate` outcome to the **primary session** rather than deciding
  it with an expensive subagent; do not silently default to `accept` or `fix`,
  and block archive until the escalation is resolved.
- Guarantee acceptance is a **review outcome, not an approval authority**: it
  never releases a `pause_before` gate, never satisfies the operator
  `acceptance` receipt for an orchestrator-created change, and never replaces
  the implementation review verdict.
- Add a forward-only supervisor-ledger migration (v6 → v7) recording the
  acceptance verdict: job, change, outcome, artifact revision, reviewed
  artifact set, reason/fix prompt, fixer/verifier linkage, and created-check
  evidence.
- Add the `acceptance_invoke` adapter stage template (OpenCode first) and its
  config resolution, mirroring the existing implement/review/archive
  invocations; downstream adapters stay on the direct path and fail closed.
- Document the acceptance contract in `core/plan-supervision.md` and the
  operator workflow.

Out of scope (unchanged by this change): replacing or reinterpreting the
existing implementation review gate, budget policy
(`add-supervision-budgets` already landed), acceptance for non-supervised
runs, the broader incident-recovery policy (`add-bounded-incident-recovery`),
watchdog reconstitution (`add-watchdog-reconstitution`), and service packaging.

## Capabilities

### New Capabilities

(None.)

### Modified Capabilities

- `durable-plan-supervision`: adds the supervised acceptance stage — its
  dispatch between review and archive, the `accept`/`fix`/`escalate` outcome
  contract, the artifact revision identity and staleness rejection, the
  created-change check at the reviewed revision, the fix→fixer→verifier→fresh
  acceptance route, escalation to the primary, and the rule that acceptance
  never releases a human gate or replaces the review gate.
- `task-completeness-gates`: acceptance verdicts never self-certify completion
  — an `accept` does not check a task, release archive on its own, or waive the
  implement/review/archive task-completeness gates, and a repair consumed by
  the acceptance fix route is validated by the independent verifier.
- `plan-manifest-lifecycle`: acceptance's artifact revision is derived from the
  protected canonical plan manifest snapshot and its dependency edges together
  with the change's real artifacts, so a changed manifest or artifact
  invalidates a stale acceptance and acceptance introduces no separate
  plan-completion authority.

## Impact

- **Code:** new `lib/supervisor/acceptance.py` (artifact revision identity,
  outcome model, staleness decision); `lib/supervisor/ledger.py` (a
  forward-only v6 → v7 migration and the acceptance-review record/methods);
  `orchestrator/opsx-plan.py` (the `acceptance` stage in the loop, the
  `acceptance_invoke` resolution, `apply_acceptance_result`, the created-check
  plus revision capture, and the fix/escalate routing); `lib/orchestrator/
  base.py` (the `acceptance_invoke` adapter default); `lib/orchestrator/
  compiler.py` and `lib/orchestrator/planref.py` (stage config emission).
  Dispatch itself needs no new boundary: `journal_dispatch.gated_dispatch`
  already accepts an arbitrary stage `kind` and resolves its role/model.
- **Docs:** `core/plan-supervision.md` gains the acceptance-stage contract;
  `docs/opsx-plan-operator-workflow.md` gains the acceptance behavior in the
  supervised round description.
- **Tests:** new `tests/supervisor/test_acceptance_review.py` covering the
  artifact review set, the three outcomes, distinctness from the
  implementation review, revision binding and staleness, fresh acceptance
  after a fix, created-check/revision capture, and human-gate separation.
- **Dependencies:** builds on the archived `add-supervised-plan-lifecycle`,
  `enforce-supervised-agent-contracts`, and `register-supervised-model-roles`;
  stdlib only, no new runtime dependencies.
- **Compatibility:** legacy unregistered runs are unchanged and never enter
  the acceptance stage; the implementation review gate and the operator
  `acceptance` receipt are untouched; no new required model roles.
