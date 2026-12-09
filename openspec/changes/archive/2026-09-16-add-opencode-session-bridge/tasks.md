# Tasks: add-opencode-session-bridge

## 1. Bridge module foundation

- [x] 1.1 Create `lib/supervisor/session_bridge.py` honoring the supervisor
  package discipline (stdlib-only, importable without side effects, no imports
  of `lib.orchestrator` or other runtime packages) with a loopback
  `http.client` transport wrapper and the named error family
  (`unsupported-version`, unreachable-server, and transport failures)
- [x] 1.2 Implement the version capability check: query the server health
  endpoint, compare the reported version against the supported range, refuse
  all session operations before a successful check, and fail closed with the
  named unsupported-version error on mismatch or unreachability
- [x] 1.3 Implement the documented session API subset — create, prompt
  (async variant), result-schema parsing, lookup (session state plus
  authoritative message list), and abort — depending on no server surface
  outside the documented subset
- [x] 1.4 Add a minimal `text/event-stream` parser for the session event
  stream that yields typed hint events and tolerates malformed or partial
  frames without failing the poll path

## 2. Journal and identity integration

- [x] 2.1 Wire every side-effecting bridge operation through the existing
  journal lifecycle (intent committed in its own transaction before any server
  request, dispatch record, terminal outcome or explicit uncertain mark),
  reusing `journal_dispatch`-style mechanics rather than a parallel lifecycle
- [x] 2.2 Record the generated request identity in the action intent detail
  and embed the same machine-readable marker in the prompt payload before the
  prompt request is issued; enforce at most one in-flight prompt per session
- [x] 2.3 Implement lost-ack recovery: on an uncertain prompt launch, poll
  the authoritative message list, match the request marker, and reconcile the
  existing action; never issue a second prompt for an unreconciled in-flight
  one (deduplicate-and-re-observe per the journal contract)
- [x] 2.4 Bind dispatch identity for the bridge path: session identity and
  headless-server process identity on the dispatch record via the existing
  `bind_dispatch_identity` / `session_binding` evidence mechanism, with any
  ledger accessors being additive only (no schema migration)

## 3. Events-as-hints and authoritative polling

- [x] 3.1 Implement the authoritative poll loop over session and message
  state with bounded backoff (reusing `budgets.run_with_bounded_backoff`
  semantics): it is the sole path to terminal results, usage figures, and the
  typed result-schema
- [x] 3.2 Connect the event-stream consumer as hints only: a hint accelerates
  or schedules a poll and is never recorded as an outcome; orphan events
  matching no journaled action are at most evidence
- [x] 3.3 Implement duplicate and out-of-order tolerance: recognize repeated
  message/part identities against the journaled dispatch before recording
  evidence or usage, so nothing is double-applied or double-billed
- [x] 3.4 Implement stream-loss and no-replay handling: on disconnect or a
  reconnect gap, converge by polling without requesting replay or assuming
  missed events' contents

## 4. Session lifetime and briefing

- [x] 4.1 Extend the service host (`lib/orchestrator/supervision.py`) to own
  session lifetime: launch the headless server in the worker domain via the
  authenticated restricted-process launcher (no new endpoint verb), bind a
  job-specific loopback address, and journal the server process identity
- [x] 4.2 Implement adopt-by-lookup on service restart: resolve the job's
  recorded session identity through lookup and adopt the live session,
  launching a replacement only when lookup shows the session is gone
- [x] 4.3 Record and expose the primary session linkage (server address plus
  session id) from registration so an operator's interactive chat starts or
  attaches to the same service-managed session
- [x] 4.4 Implement the briefing composer: build bounded prompt context from
  the broker authority state, the ledger job record and plan snapshot
  reference, active and unreconciled uncertain actions (rendered as blocking
  state), budget and reservation state, and incident history including
  previous failed remedies — never transcript-only replay
- [x] 4.5 Implement the documented bounding rule: blocking items (uncertain
  actions, pending gates) are always retained in full and overflow is shed
  from the oldest non-blocking detail first; apply a bounded re-brief to an
  adopted session and the full bounded briefing to a replacement session

## 5. Budget integration

- [x] 5.1 Reserve budget for the `supervisor` role through the existing
  reservation boundary before each primary prompt side effect
- [x] 5.2 Reconcile observed usage from the polled result payload after the
  terminal state, recorded as evidence through the same boundary as stage
  dispatches, with replay deduplication by dispatch identity so a recovered
  prompt is never double-billed
- [x] 5.3 Retain unknown or interrupted prompt reservations per the budgets
  contract rather than releasing them

## 6. Contract documentation

- [x] 6.1 Add the session bridge section to `core/plan-supervision.md`: the
  documented versioned API subset and result-schema, the version capability
  check with the pinned supported range, service-owned session lifetime in
  the worker domain, adopt-by-lookup and the primary session linkage,
  identity-before-prompt journaling, events-as-hints semantics, the briefing
  composition and bounding rule, and the budget reserve/reconcile routing for
  supervisor-primary usage

## 7. Tests and validation

- [x] 7.1 Create `tests/supervisor/test_session_bridge.py` with a loopback
  fake OpenCode server (stdlib `http.server` in a thread) implementing the
  documented subset plus fault knobs: version mismatch, accept-then-drop-ack,
  duplicate and out-of-order events, stream disconnect without replay, and
  slow terminal state; real local subprocesses stand in for the headless
  server where process identity matters; fake model inputs; no external
  network
- [x] 7.2 Assert the documented API and version capability check: supported
  range gating, refusal before a successful check, and named
  unsupported-version failure
- [x] 7.3 Assert identity-before-prompt behavior: identities durable in the
  journal before the side effect, and lost-ack recovery via request identity
  reconciling the existing action without a duplicate prompt
- [x] 7.4 Assert service-owned session lifetime: worker-domain launch,
  adopt-by-lookup on restart, and interactive attach via the recorded linkage
- [x] 7.5 Assert reconnect briefing from authority plus ledger: bounded
  content, blocking rendering of uncertain actions, and no transcript-only
  replay
- [x] 7.6 Assert hint-only event handling: duplicate and out-of-order
  tolerance, stream-loss poll fallback, and no-replay convergence
- [x] 7.7 Assert budget routing: reservation before prompt, reconcile after,
  retained unknown/interrupted reservations, and no double billing on replay
- [x] 7.8 Run `python3 -m unittest discover -t . -s tests` and
  `node tests/opencode/test-opsx-usage-emitter.js` from the repository root;
  both pass
- [x] 7.9 Run `openspec validate add-opencode-session-bridge --strict`; it
  passes
