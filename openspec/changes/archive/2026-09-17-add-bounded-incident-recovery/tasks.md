## 1. Ledger incident lifecycle

- [x] 1.1 Add incident state constants (`open`, `recovering`, terminal `resolved`/`escalated`), legal transitions, and terminal-state guards to `lib/supervisor/ledger.py`
- [x] 1.2 Add a forward-only v7 → v8 migration that adds a nullable `signature` column and index to `incidents`, preserving existing rows and reusing the single-transaction migration chain
- [x] 1.3 Extend `record_incident` to accept an optional signature, and add `transition_incident` (guarded, durable, named error on illegal/terminal transitions and unknown incident)
- [x] 1.4 Fix the reconnect briefing in `lib/supervisor/session_bridge.py` to look up incident attempts by the incident's signature rather than its `kind`
- [x] 1.5 Extend `lib/supervisor/ledger.py` contact-sheet tests for the v8 migration, signature linking, and legal/illegal incident transitions in `tests/supervisor/test_incident_recovery.py`

## 2. Recovery classification and standing grants

- [x] 2.1 Create `lib/supervisor/recovery.py` with the closed incident-class vocabulary and the class → bounded-path mapping, including a runtime-defect class
- [x] 2.2 Implement pure failure classification: transient provider (5xx/timeout/reset), permanent provider (auth/billing/quota/config), undetermined (treated as permanent), and runtime defect
- [x] 2.3 Implement the closed remedy vocabulary and per-class permitted-remedy validation, refusing an out-of-set remedy as a policy violation
- [x] 2.4 Add the versioned `standing_grants` payload to the protected job policy: define the schema version, validate on write, decode on read, and fail closed for absent or `legacy_unversioned` values
- [x] 2.5 Implement standing-grant evaluation: an effect is authorized only when covered and within bounds, only after a passing independent verdict, and grant changes remain operator-revision only
- [x] 2.6 Add pure unit tests for classification, remedy validation, and standing-grant evaluation (including absent grant and worker attempt to widen)

## 3. Bounded recovery orchestration

- [x] 3.1 Implement the recovery entry point that opens an incident, records the primary-chosen remedy, and dispatches the fixer then verifier through the existing journaled dispatch boundary
- [x] 3.2 Gate the repair-consuming effect (`commit`, `reset`, `resume`) on `assert_repair_consumable`, keeping fixer/verifier dispatches as repair production rather than repair consumption
- [x] 3.3 Implement bounded retry for transient provider failures using the existing backoff helper, and escalation via `blocker_state` for permanent/unclassified failures
- [x] 3.4 Implement per-signature recovery attempt bounding that survives `opsx-plan reset` and escalates on exhaustion
- [x] 3.5 Implement the delta `MODIFIED` identity repair path that derives the corrected identity from the canonical spec and preserves canonical intent
- [x] 3.6 Implement the dirty-worktree path: record unrelated worktree state, restrict the repair to authorized paths, and verify unrelated tracked/staged/untracked work is intact; refuse destructive remedies
- [x] 3.7 Implement the partial-archive/failed-fast-check path that routes to a fresh review over the repaired revision without asserting completion
- [x] 3.8 Implement the process-interruption path that reconciles an uncertain action from evidence before any resume and escalates when it cannot be reconciled
- [x] 3.9 Implement the runtime-defect path that records an operator blocker and exposes no API that edits, reloads, or deploys the installed service

## 4. Service tool verb

- [x] 4.1 Add the scoped `choose_remedy` worker-actions verb to `lib/supervisor/service_tool.py` and its endpoint handler, journaled before the repair side effect
- [x] 4.2 Validate the chosen remedy against the incident's class in the endpoint, refuse out-of-set choices with a recorded `policy_violation`, and keep the verb inside the worker-domain authorization boundary
- [x] 4.3 Test the new verb, its journaling, and its refusals with the existing endpoint/agent-contract harness

## 5. Orchestrator wiring

- [x] 5.1 Route failed supervised inner dispatches and exhausted invalid results to incident classification and recovery, leaving the legacy path unchanged
- [x] 5.2 Route the `finding_recurrence_exceeded` branch for a registered job to bounded recovery, marking the change failed only when recovery escalates or its bound is exhausted
- [x] 5.3 Route partial-archive and failed post-archive fast-check outcomes to the appropriate fresh-review recovery path without treating the prior archive as done
- [x] 5.4 Detect a dirty worktree before an archive/commit that requires a clean tree and route it to the preserving recovery path
- [x] 5.5 Guard every recovery hook on the registered-job check so an unregistered run consults no recovery code and its behavior is unchanged

## 6. Documentation

- [x] 6.1 Document the incident lifecycle, the closed failure-class/remedy model, the primary/fixer/verifier recovery loop, the standing grant, and the runtime-defect rule in `core/plan-supervision.md`

## 7. Verification

- [x] 7.1 Add `tests/supervisor/test_incident_recovery.py` assertions that each named class maps to its bounded path and that transient 5xx and permanent errors diverge
- [x] 7.2 Assert delta identity repair preserves canonical intent, and that all unrelated worktree work is preserved
- [x] 7.3 Assert recovery follows primary-chosen fixer plus independent diff verification before commit/reset/resume, and that partial-archive rework gets a fresh review
- [x] 7.4 Assert identical incident loops are bounded and survive `opsx-plan reset`, and that a runtime defect produces an operator blocker with no service mutation
- [x] 7.5 Run `python3 -m unittest discover -t . -s tests` from the repository root and fix any failures
- [x] 7.6 Run `node tests/opencode/test-opsx-usage-emitter.js` from the repository root and fix any failures
- [x] 7.7 Run `openspec validate add-bounded-incident-recovery --strict` and confirm it passes
