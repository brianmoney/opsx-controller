# Design: add-bounded-incident-recovery

## Context

See proposal.md — Why. The load-bearing current state:

- `lib/supervisor/ledger.py` (schema v7) has an `incidents` table
  (`job_id`, `run_id`, `kind`, `state`, `summary`, timestamps) whose `state`
  is written `"open"` and never changes; `record_incident` bumps the job's
  `high_water_incident`. A separate `incident_attempts` table (added v3) keys a
  durable count by `sha256(kind|change_id|stage|discriminator)` from
  `budgets.incident_signature`. Nothing links an incident row to its signature,
  and the reconnect briefing queries attempts by `kind` — a different string
  from the gate's signature.
- `lib/supervisor/budgets.py` owns `incident_signature`, `max_incident_attempts`,
  `record_incident_attempt` (raising `BoundedAttemptsExceededError`),
  `run_with_bounded_backoff`, and `blocker_state`. These are pure decision
  helpers over injected I/O.
- `lib/supervisor/agent_contracts.py` already implements the non-self-certifying
  repair gate: `check_verifier_independence`, `repair_consumable`,
  `assert_repair_consumable`, `record_repair_evidence`, `repair_state_from_ledger`,
  and `record_policy_violation`. `REPAIR_CONSUMING_TRANSITIONS = ("resume",
  "dispatch", "commit", "reset", "release_delegated_gate")`. The fixer and
  verifier agents (`opsx-fixer`, `opsx-verifier`) and their capability
  contracts exist.
- `lib/supervisor/lifecycle.py` owns the job state machine, stop boundaries, and
  human waits; `lib/supervisor/broker.py` owns delegated gates and bounded
  `service_reset`; `lib/supervisor/service_tool.py` exposes the worker endpoint
  verbs. No standing-grant concept exists.
- `orchestrator/opsx-plan.py` records failed dispatch attempts via
  `supervised_gate_record_incident`, reconciles uncertain actions in
  `_recover_supervised_dispatch`, and marks a change failed on
  `finding_recurrence_exceeded` in `apply_review_result`. Legacy unregistered
  runs share this engine but must not gain a recovery dependency.

## Goals / Non-Goals

**Goals:**

- One stdlib-only `lib/supervisor/recovery.py` owns failure classification, the
  bounded recovery model, and the fixer/verifier routing, so the library paths
  and the orchestrator consume one implementation.
- Incidents become a governed lifecycle linked to their attempt signature.
- Recovery is explicit: primary-chosen remedy, cheap fixer, independent verifier,
  operator-established standing grant.
- The known failure classes get bounded, class-specific repairs that preserve
  canonical intent and unrelated work.
- Legacy unregistered execution is byte-for-byte unchanged apart from incidents
  that never arise for it.

**Non-Goals:**

- Watchdog liveness/classification and reconstitution (`add-watchdog-reconstitution`).
- Observability projections beyond the durable incident/recovery records
  (`add-supervision-observability`).
- OCI/service packaging and any self-repair or self-deploy of the installed
  runtime.
- New model roles, vendor model IDs, or pricing; budgets and deadlines math.
- Changing the existing implement/review/archive loop, its gates, or
  unsupervised recurrence behavior.

## Decisions

### D1. A single recovery module, split pure decision from orchestration

`lib/supervisor/recovery.py` exposes pure functions — failure classification, a
closed per-class remedy vocabulary, standing-grant evaluation, and the
class-to-path mapping — and an orchestration entry that consumes the ledger,
broker, and an injected dispatch callback. Keeping classification pure makes
"transient vs permanent" and "known vs unknown class" testable without I/O and
prevents a model or worker from choosing its own class.

*Alternatives considered:* classifying inside the orchestrator (not reusable by
the endpoint/service paths and untestable in isolation); a new subpackage (the
existing module-import discipline and installer copy treat `lib/supervisor/*.py`
as one package, so one module fits without installer churn).

### D2. One forward-only migration adds the incident signature link

Migration v7 → v8 adds a nullable `signature` column to `incidents` (plus an
index), and incident lifecycle constants (`open`, `recovering`, terminal
`resolved`/`escalated`) with legal-transition guards and `transition_incident`.
`record_incident` gains an optional signature so new incidents link to the
signature the gate already uses. Legacy rows keep a NULL signature and are
classified as unlinked rather than reinterpreted. The reconnect briefing is
corrected to look up attempts by the incident's signature, not its `kind`.

*Alternatives considered:* keying recovery state off `incident_attempts` alone
(no place to record resolution or the chosen remedy); a separate
`incident_state` table (needless join and a second identity authority).

### D3. A closed incident-class and remedy vocabulary

Recovery defines a closed set of classes — exhausted invalid-result,
transient provider failure, permanent provider error, delta identity mismatch,
dirty worktree, recurring findings, process interruption, partial archive, and
root runtime defect — each mapping to a bounded path and an allowed remedy set.
Remedies are a fixed vocabulary (for example: bounded transient retry,
corrective re-dispatch, artifact repair, uncertain-action reconciliation,
fresh review, escalate, report runtime defect). An unclassified failure maps to
escalation, never to a guessed repair. The primary may choose only a remedy the
incident's class permits; anything else is refused and recorded as a policy
violation.

*Alternatives considered:* a free-form remedy string (unverifiable and
unbounded); one remedy per class (too rigid for e.g. a dirty worktree that can
be preserved or escalated).

### D4. The primary chooses through one new scoped service verb

The worker-actions endpoint gains one `choose_remedy` verb (same worker-domain
authorization, journaled like every service-tool action) carrying the incident
id and the chosen remedy. The endpoint validates the remedy against the
incident's class, records the choice as action evidence before the repair's
side effect, and rejects an out-of-set choice as a policy violation. The
primary still holds no operator authority and runs no arbitrary Bash or Task.

*Alternatives considered:* reusing the generic `request_action` (the remedy
needs class-aware validation and a distinct journaled action, which a generic
verb would blur); an operator endpoint verb (the primary is a model session and
must not reach the operator endpoint).

### D5. The standing grant is a versioned protected-policy payload

A `standing_grants` payload joins `model_selection`, `inexpensive_allowlist`,
`budgets`, and `deadlines` in the protected job policy: a `version` key with an
effects allowlist and effect bounds, validated on write and decoded on read
under one schema version. It changes only through an explicit operator
revision, survives `opsx-plan reset`, and fails closed when absent or
`legacy_unversioned`, authorizing no recovery effect.

*Alternatives considered:* a dedicated grant table (a second policy authority
that could drift from the policy revision discipline); reusing `max_service_resets`
(that bounds operator/service resets, not verified recovery effects, and
carries no per-effect authorization).

### D6. The independent-verification gate fires on the durable effect, not on the repair's own dispatches

The fixer and verifier dispatches are the *repair-producing* path; gating them
on a verdict that does not exist yet would deadlock. Recovery therefore treats
its fixer/verifier dispatches as repair production and invokes the existing
`assert_repair_consumable` on the *repair-consuming* effect — the commit, reset,
or resume — reusing the current `commit`/`reset`/`resume` transitions and the
`repair_verdict` evidence. A fixer-only report, a same-session verdict, a
missing `diff_reviewed`, or a contradicting verdict blocks the durable effect
exactly as it does for the acceptance repair loop today.

*Alternatives considered:* a parallel recovery-verification gate (a second
implementation of independence that could diverge); gating `dispatch` broadly
(wrongly blocks the verifier dispatch that produces the verdict).

### D7. Orchestrator failures classify into incidents; legacy runs do not

In the supervised path, a failed inner dispatch, an exhausted invalid result, a
partial archive/failed fast check, and the `finding_recurrence_exceeded` branch
record a classified incident (with signature) and enter recovery instead of
replaying or immediately failing. Transient provider failures reuse
`run_with_bounded_backoff`; permanent provider errors and runtime defects
escalate through `blocker_state`. The recurrence branch marks the change failed
only once recovery escalates or its bound is exhausted. Every one of these
hooks is guarded by the registered-job check, so an unregistered run consults
no recovery code and its recurrence handling stays terminal.

*Alternatives considered:* wiring recovery into the run engine's generic error
path (it would catch classification for non-supervision failures and change
legacy behavior); recovering only in the service host (the orchestrator owns
the dispatch failures being repaired).

### D8. Dirty-worktree and partial-archive repairs use non-destructive operations only

The dirty-worktree path records the unrelated worktree state before touching
anything, restricts the repair to the paths the remedy names, and verifies
afterward that unrelated tracked, staged, and untracked work is intact. It
never uses a destructive git form (no whole-tree reset/checkout/stash of
unrelated work), and a remedy proposing one is refused by the vocabulary. The
partial-archive path reuses the existing archive/fast-check ground truth and
routes to a fresh review, never asserting completion itself.

*Alternatives considered:* allowing a clean-tree reset guarded by a backup
(still capable of dropping untracked work and contradicting the
preserve-everything requirement); repairing the archive in place (bypasses the
review loop and the round budget).

### D9. Runtime defects are a terminal classification with no repair path

Failures originating in the installed runtime or service (import/module
errors, schema-version mismatches, internal invariant failures) classify as
`runtime_defect`, whose only path is an operator blocker record. The recovery
module has no API that writes installed locations, reloads, or deploys the
service, which makes the guarantee structural rather than procedural.

## Risks / Trade-offs

- Incident signature link migrates a live table → one additive, forward-only v8
  migration in a single transaction; legacy rows keep NULL and remain readable.
- Recovery could become a second progression authority → it repairs through the
  existing lifecycle boundaries and the implement/review/archive loop, and the
  specs forbid it from marking a change or plan complete.
- The primary could choose a harmful remedy → remedies are a closed,
  class-scoped vocabulary; out-of-set choices are refused with a recorded
  policy_violation.
- A standing grant could silently widen authority → operator-only, versioned,
  explicit revision, fail-closed when absent; no worker or model path can
  create or widen it.
- Correcting the briefing's attempt lookup changes an existing projection → the
  corrected lookup returns the same data the gate uses; the old `kind`-keyed
  lookup was returning zero/wrong counts, and tests pin the corrected behavior.
- Classification errors could retry a permanent failure → undetermined class is
  permanent, so the worst case is escalation, not an unbounded retry.

## Migration Plan

1. Land `lib/supervisor/recovery.py`, the v8 ledger migration, the lifecycle
   and standing-grant policy additions, the `choose_remedy` verb, the
   orchestrator hooks, and their tests.
2. Maintainer reinstalls the runtime: `bash install.sh --global --verify` —
   required, since the installed `lib/supervisor` and `lib/orchestrator`
   packages are what actually run.
3. Existing ledgers at v7 or older migrate forward on first open; no data is
   rewritten beyond the migration transaction.
4. Rollback: legacy runs never touch the recovery surface. A job registered
   under this change keeps its newer-schema ledger; reverting the runtime makes
   older code refuse it with the documented named schema error rather than
   corrupting it.

## Open Questions

None that change the specs. The concrete remedy names and the exact
standing-grant bound fields are implementation choices settled against
`tests/supervisor/test_incident_recovery.py`; the observability change owns any
report projection of recovery state.
