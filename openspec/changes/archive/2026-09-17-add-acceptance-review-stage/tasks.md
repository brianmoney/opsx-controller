# Tasks: add-acceptance-review-stage

## 1. Acceptance core module and ledger migration

- [x] 1.1 Create `lib/supervisor/acceptance.py` (stdlib-only, import-cycle
  clean): the acceptance outcome model (`accept`, `fix`, `escalate`), the
  artifact review set (canonical manifest snapshot and dependency edges,
  proposal, design, tasks, spec deltas with their delta identity, referenced
  canonical specs, tracked change diff), `artifact_revision(...)` as a
  canonicalized content hash, and a pure staleness decision comparing a
  recorded revision to the current one
- [x] 1.2 Add a forward-only ledger migration in `lib/supervisor/ledger.py`,
  chained on the schema head at merge time (currently v6 → v7):
  an `acceptance_reviews` table (job id, change id, outcome, artifact
  revision, reviewed artifact set, reason, fix prompt, dispatch action id,
  session id, created-check evidence, created at) with a lookup index, plus
  `record_acceptance_review` and `latest_acceptance_review` methods; older
  ledgers migrate, newer fail with the named version error
- [x] 1.3 Keep the acceptance revision binding disjoint from approval
  checkpoint binding: acceptance never writes or reads a broker receipt, and
  the broker's `material_hash` inputs and behavior are unchanged

## 2. Run-loop acceptance stage

- [x] 2.1 Add the `acceptance_invoke` template to
  `lib/orchestrator/base.py`'s OpenCode adapter defaults (pinned to
  `opsx-acceptance-reviewer` and the role's model/variant env), resolve it in
  the loop's stage config, and fail closed with a named error when a stage
  invocation is unconfigured rather than skipping the stage
- [x] 2.2 Add `acceptance` to the supervised run loop's stage vocabulary in
  `orchestrator/opsx-plan.py`, dispatched through the existing
  `supervised_gated_reserve` / `journal_dispatch.gated_dispatch` boundary under
  the `acceptance_reviewer` role, so lock, authority, model-policy, budget,
  repair, and stop gates apply unchanged
- [x] 2.3 Insert the stage between implementation review `pass` and archive:
  `apply_review_result` routes a `pass` to the acceptance stage instead of
  directly to archive, and the loop advances to archive only on acceptance
  `accept`; the implement/review/archive loop and its gates remain the
  progression authority
- [x] 2.4 Implement `apply_acceptance_result`: parse the reviewer's single JSON
  line with the existing stage parser, validate the outcome against
  `accept|fix|escalate`, and record the verdict, artifact revision, and
  reviewed artifact set through the ledger

## 3. Revision capture and created-change check

- [x] 3.1 At the start of an acceptance attempt, run the change's configured
  created-change check via the existing `groundtruth.verify_change_created`
  path and capture the artifact revision immediately after it; a non-zero or
  timed-out check blocks the stage with the recorded reason and no `accept` is
  recorded
- [x] 3.2 Recompute the artifact revision after the reviewer returns and before
  the service records `accept`; a revision mismatch marks the verdict stale,
  rejects it as satisfying the stage, and causes a fresh acceptance over the
  new revision
- [x] 3.3 Persist the per-change acceptance posture in the JSON projection
  (outcome, artifact revision, blocking escalation) as a projection of ledger
  state, never as an authority, and surface a stale or unresolved verdict
  instead of hiding it

## 4. Fix and escalate routing

- [x] 4.1 On `fix`, dispatch the job's pinned `fixer` role with the defect and
  the check that must pass, and route the repair through the existing repair
  gate so the independent `verifier` must validate the real diff before the
  repair is consumed
- [x] 4.2 After a verified repair, recompute the artifact revision and run a
  fresh acceptance; bound the fix route by the change's existing
  `round`/`max_rounds` and fail the change with a reason naming the unrepaired
  defect on exhaustion
- [x] 4.3 On `escalate`, record unresolved blocking state, return the judgment
  to the primary session, and prevent advancement to archive while unresolved;
  never default to `accept` or `fix`

## 5. Gate separation

- [x] 5.1 Enforce that acceptance is a review outcome, not an approval
  authority: an `accept` verdict releases no `pause_before` /
  `pause_before_human_only` gate, does not satisfy the operator `acceptance`
  receipt for an orchestrator-created change, and does not replace the
  implementation review verdict or its task-completeness gates
- [x] 5.2 Confirm the acceptance stage never marks a task complete and never
  waives the implement/review/archive task-completeness gates; an unchecked
  automatable task remains blocking regardless of an `accept`

## 6. Documentation

- [x] 6.1 Extend `core/plan-supervision.md` with the acceptance-stage contract:
  its position between review and archive, the artifact review set, the
  artifact revision identity and staleness rule, the created-change check at
  the reviewed revision, the fix→fixer→verifier→fresh-acceptance route, the
  escalate-to-primary route, and the rule that acceptance releases no human
  gate and replaces no review gate
- [x] 6.2 Extend `docs/opsx-plan-operator-workflow.md`'s supervised round
  description with the acceptance stage, its outcomes, and the staleness/
  escalation behavior an operator should expect

## 7. Tests

- [x] 7.1 Create `tests/supervisor/test_acceptance_review.py` asserting: the
  artifact review set is the change's real artifacts; the three outcomes
  (`accept`, `fix`, `escalate`) each drive their defined transition; the
  acceptance verdict is distinct from the implementation review verdict and
  leaves `last_review` unchanged; the artifact revision is captured before
  dispatch and a changed artifact makes a recorded verdict stale; a stale
  `accept` for a different revision is rejected; an approval receipt does not
  satisfy acceptance; the created-change check runs and the revision is
  captured immediately after it, with a failing check blocking acceptance
- [x] 7.2 Add fix-route tests: `fix` dispatches the pinned `fixer` role, a
  fixer repair is not consumed until the independent `verifier` validates the
  real diff, a verified repair triggers a fresh acceptance over the new
  revision, and the route is bounded by the round budget with a named failure
  on exhaustion
- [x] 7.3 Add escalation and gate-separation tests: `escalate` returns to the
  primary, is never defaulted to `accept`/`fix`, and blocks archive; an
  `accept` does not release a human-only gate; the operator `acceptance`
  receipt for a created change is still required; an unchecked automatable
  task still blocks and no task is checked by acceptance
- [x] 7.4 Add migration tests: a ledger at the prior schema head (v6) migrates
  forward with jobs, receipts, policies, waits, and snapshots preserved, the
  `acceptance_reviews` table is usable post-migration, and a newer-than-code
  ledger is refused with the named version error
- [x] 7.5 Verify `lib/supervisor/` imports stay acyclic: `python3 -m unittest
  tests.supervisor.test_module_layout`

## 8. Validation

- [x] 8.1 Run `python3 -m unittest discover -t . -s tests` from the
  repository root — all tests pass
- [x] 8.2 Run `node tests/opencode/test-opsx-usage-emitter.js` — passes
- [x] 8.3 Run `openspec validate add-acceptance-review-stage --strict` —
  passes
