# Design: fix-supervised-accept-endpoint

## Context

See `proposal.md` — Why for motivation. The current state that shapes this
design:

- The mediated operator path already exists and is correct up to the transport
  boundary: `cmd_accept` routes a registered job to
  `lib/orchestrator/cmd_gates.py::_mediated_accept` (`:202`), which verifies
  `groundtruth.verify_change_created` per change and then calls
  `supervision_mod.call_operator(job_id, "accept", change_ids=...)` (`:228-230`).
- The receiving side was the gap: `OPERATOR_HANDLERS`
  (`lib/supervisor/endpoints.py:933`) did not list `accept`, and
  `Endpoint.resolve` (`:1066`) refuses unknown verbs, so a live invocation
  failed instead of recording a receipt.
- The receipt primitive is done and unchanged: `broker.record_acceptance`
  (`lib/supervisor/broker.py:707`) enforces the operator principal, deduplicates
  change ids, binds one durable receipt per change to the current material
  revision in a single transaction, fails closed before commit via
  `require_projection_writer`, and regenerates the JSON projection.
- The endpoint already has the helpers this handler needs:
  `_require_mutable_job` (`endpoints.py:187`), `_principal_for` (`:156`),
  `_requested_change_ids` (`:177`), and `handler_tables_are_disjoint` (`:967`),
  which checks both verb names and handler function identities.
- Coverage was fake-only: `tests/supervisor/test_broker_approvals.py` exercised
  `accept` through a test transport (`:235-282`) whose accept branch (`:261-265`)
  answered successfully while the production table would have refused the verb.

## Goals / Non-Goals

**Goals:**

- Make the documented operator `accept` path succeed end-to-end for a
  registered job, with the durable acceptance receipt and projection
  regeneration observable over the real dispatch surface.
- Keep acceptance operator-only: unreachable from the worker-actions endpoint,
  with the dispatch tables' verb and handler disjointness preserved.
- Close the coverage gap that let a test double mask a missing production
  handler.

**Non-Goals:**

- No CLI, runbook, or operator-workflow change: the mediated path, ground-truth
  check, and projection regeneration are already correct.
- No new receipt kind, ledger schema change, or migration.
- No delegated acceptance: acceptance is not a `pause_before` gate, so no
  human-only/delegated authority resolution applies.
- No change to the worker endpoint surface or to legacy/unsupervised runs.

## Decisions

### D1. Acceptance stays on the operator endpoint, mirroring `approve`

`_operator_accept` sits beside `_operator_approve`, is registered under
`"accept"` in `OPERATOR_HANDLERS`, and is deliberately absent from
`WORKER_HANDLERS`. Acceptance is operator authority: the mediated CLI path is
human-initiated, the operator endpoint is authenticated by OS peer credentials,
and `record_acceptance` itself refuses any non-operator principal. Exposing the
verb on the worker table would contradict the spec requirement that the worker
endpoint carries no operator authority.

Alternative considered: reuse the worker endpoint's delegated-gate release.
Rejected — acceptance is not a `pause_before` gate and the delegated path is
scoped to a policy-bound approval, not a receipt.

Alternative considered: add a third endpoint for receipts. Rejected — the
operator/worker split already expresses this boundary; a new endpoint would
widen the surface for no gain.

### D2. A dedicated handler function, not a parameterized approve

`_operator_accept` is its own function even though it shares the approve shape.
Two reasons:

- `handler_tables_are_disjoint` compares handler function identities as well as
  verb names; a shared function would be a structural violation, not just a
  naming one.
- The response shape differs (`accepted` vs `approved`) and acceptance has no
  authority-resolution step, so the bodies would diverge quickly.

The handler stays thin by reusing the existing helpers in the same order as
approve: resolve the mutable job through `_require_mutable_job` (a terminal job
refuses further receipts), build the operator principal from the peer
credentials via `_principal_for`, normalize the requested change ids via
`_requested_change_ids`, and record through `broker.record_acceptance`.

### D3. Reuse the transactional `broker.record_acceptance` unchanged

The handler adds no receipt logic of its own. `record_acceptance` already owns
every property the capability spec requires: one transaction for the batch,
binding to the change's current material revision, operator-principal
enforcement, fail-closed projection-writer check before commit, and projection
regeneration after. Re-implementing or widening it in the endpoint would
duplicate the transaction/binding rules and risk drift.

Alternative considered: inline the receipt write in the handler. Rejected —
same transaction and binding logic, now in two places.

### D4. Prove the verb over the real dispatch surface

The regression risk this change addresses is specifically that a fake transport
answered a verb the real table refused. The endpoint test therefore drives
`{"verb": "accept", ...}` through `broker_client.serve_one` over a real
socketpair with the ledger resolver, after which it asserts the durable
`acceptance` receipt and that the persisted projection marks the change
accepted without any caller callback. The test transport's accept response key
is aligned to the real handler's `accepted` so a shape mismatch cannot hide
behind the fake either. The lifecycle suite additionally asserts `"accept"` is a
registered operator verb while the tables remain disjoint.

Alternative considered: keep the fake-transport test as the accept coverage and
assert the table entry separately. Rejected — that is the exact coverage shape
that let the bug land.

### D5. Leave the mediated CLI path untouched

`_mediated_accept` already performs the operator-side ground-truth check before
sending and regenerates the projection after, so the fix is confined to the
service's dispatch table and handler. No client-facing code changes.

Alternative considered: have a registered job bypass the broker and write the
receipt locally. Rejected — it would move operator authority into the worker
domain and break the authority boundary.

## Risks / Trade-offs

- **The accept and approve handlers drift apart.** → The bodies are intentional
  mirrors using the same helpers, and both are covered by tests over the real
  surface.
- **The verb leaks onto the worker endpoint later.** →
  `handler_tables_are_disjoint()` checks verb names and function identities,
  and the lifecycle test enumerates the registered operator verbs.
- **The fake transport diverges from the real handler again.** → Its response
  key is aligned, and the accept coverage no longer depends on the fake.
- **A host runs stale installed code and still refuses `accept`.** → The fix
  ships in `lib/supervisor`; the migration below requires a reinstall and a
  service restart.

## Migration

No ledger schema or data migration. `lib/supervisor` is part of the installed
runtime, so a host running the supervision service deploys the fix with
`bash install.sh --global --verify` and a restart of `opsx-supervise.service`.
Until then the installed endpoint keeps refusing the verb; repository tests and
unsupervised runs are unaffected.
