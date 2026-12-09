# Proposal: add-opencode-session-bridge

## Why

The archived supervision changes gave a registered job everything except the
session it is supposed to own: the ledger, the authority boundary, the broker,
the execution lock, budgets, and the journaled dispatch path all exist, but
the frontier primary OpenCode session has no managed runtime. Stage workers
still run as one-shot `opencode run` subprocesses; nothing owns a long-lived
primary session, so a supervised job cannot survive a service restart with its
primary intact, a lost prompt acknowledgement would be unrecoverable, streamed
session events would have to be trusted as truth, and a reconnect could only
replay a transcript. The budgets change already anticipated this gap: it
defined the supervisor-primary pricing and reservation primitive but wired no
call site, explicitly deferring that to this change. This change implements
the OpenCode session bridge over the action journal, so the primary session is
service-owned, identity-first, and re-briefed from the authority store and
ledger rather than from transcript alone.

## What Changes

- Add a stdlib-only OpenCode session bridge that speaks to a headless
  `opencode serve` instance over loopback HTTP, exposing a documented,
  versioned session API: create, prompt, result-schema, lookup, and abort,
  gated by a version capability check that fails closed with a named error on
  an unsupported server.
- Make the service own supervised primary session lifetime: it launches and
  supervises the headless session in the worker domain (every model session,
  including the frontier primary, runs in the worker domain), adopts an
  existing session by lookup after a restart instead of blind respawn, and
  lets an operator's interactive chat start or attach to the same
  service-managed session via the primary session linkage recorded at
  registration.
- Record request and action identities before any prompt side effect: every
  bridge operation is a journaled action whose intent and discoverable request
  identity are committed first, so a lost launch acknowledgement is resolved
  by lookup against the recorded identity rather than by re-prompting.
- Treat streamed session events as hints only. Authoritative state comes from
  polling the session API; lost, duplicate, out-of-order, and no-replay event
  cases all converge on the same authoritative poll.
- Derive reconnect and new-session briefings from the authority store, the
  ledger, active and uncertain actions, budget state, and previous failed
  remedies — a bounded briefing — instead of transcript-only replay.
- Route supervisor-primary model usage through the existing budget
  reserve/reconcile boundary: reserve before the prompt, reconcile observed
  usage after, and retain unknown or interrupted reservations.
- Keep the existing direct-dispatch execution model for non-supervised runs
  exactly as it is; the bridge activates only for registered supervised jobs.

Out of scope (unchanged by this change): non-OpenCode adapters and their
session bridges, agent allowlists and per-role tool contracts
(`enforce-supervised-agent-contracts`), lifecycle registration commands
(`add-supervised-plan-lifecycle`), watchdog behavior, the acceptance stage,
and any change to the journal ledger schema or the budget, broker, and lock
semantics established by the dependency changes.

## Capabilities

### New Capabilities

(None.)

### Modified Capabilities

- `durable-plan-supervision`: adds the session bridge contract — a documented,
  version-checked session API (create, prompt, result-schema, lookup, abort);
  service-owned session lifetime in the worker domain with adopt-by-lookup
  after restart and interactive attach via the primary session linkage;
  request and action identities journaled before prompt side effects;
  events-as-hints with authoritative polling; reconnect briefing composed from
  the authority store and ledger rather than transcript replay; and
  supervisor-primary usage routed through the budget reserve/reconcile
  boundary.
- `plan-driven-opencode-execution`: adds the supervised primary-session
  execution path for OpenCode — for a registered supervised job the primary
  session is driven through the service-managed bridge while stage workers
  keep direct dispatch — and pins that non-supervised runs keep the existing
  one-shot `opencode run` direct dispatch with no bridge or server dependency.

`orchestrator-module-layout` is intentionally not modified: the bridge lives
in the supervisor runtime package alongside the ledger, broker, and endpoints
it integrates with, is deployed by the existing whole-directory installer
copy, and adds no new entrypoint surface. `plan-manifest-lifecycle` is
intentionally not modified: this change consumes the registration-time
manifest snapshot and primary session linkage as data; no manifest, derived
manifest, or JSON execution-state requirement changes.

## Impact

- **Code:** a new `lib/supervisor/session_bridge.py` module (stdlib-only
  `http.client` transport, the documented session API subset, version
  capability check, events-as-hints consumer with authoritative polling,
  briefing composer) integrating `lib/supervisor/ledger.py` (journal
  lifecycle, dispatch identity binding — additive accessors only, no schema
  change expected), `lib/supervisor/budgets.py` (supervisor-primary
  reserve/reconcile), and the service host in `lib/orchestrator/supervision.py`
  (session lifetime ownership, adopt-by-lookup on boot); no change to the
  direct-dispatch call sites in `orchestrator/opsx-plan.py`.
- **Docs:** `core/plan-supervision.md` gains the session bridge contract: the
  versioned API subset and capability check, service-owned session lifetime,
  identity-before-prompt journaling, events-as-hints semantics, and the
  authority-plus-ledger briefing rule.
- **Tests:** new `tests/supervisor/test_session_bridge.py` with a loopback
  fake OpenCode server (stdlib `http.server` with fault knobs), real local
  subprocesses, and fake model inputs — no external network, no paid models —
  covering the documented API and version capability check, identity recording
  before prompt side effects, lost-ack recovery via request identity,
  service-owned session lifetime, reconnect briefing from authority plus
  ledger, hint-only event handling, duplicate and out-of-order tolerance, and
  authoritative poll fallback; existing supervision and orchestrator suites
  keep passing.
- **Dependencies:** builds on the archived `define-supervision-ledger-contract`,
  `establish-operator-authority-boundary`, `add-process-singleton-lock`,
  `add-supervision-budgets`, `register-supervised-model-roles`,
  `enforce-broker-mediated-approvals`, and `add-action-journal-dispatch`. No
  new runtime dependencies; stdlib only.
- **Compatibility:** no breaking changes. Legacy unregistered runs dispatch
  exactly as before with no bridge or headless-server dependency; the bridge
  activates only for registered supervised jobs.
