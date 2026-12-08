# Design: add-opencode-session-bridge

## Context

See proposal.md — Why. The supervision stack (ledger, authority boundary,
broker, lock, budgets, journaled dispatch) is archived and installed. What
does not exist anywhere in the runtime today: an HTTP client, an SSE consumer,
an OpenCode server session, or any session-id producer. Stage workers run as
one-shot `opencode run` subprocesses via `run_logged_command`; the
`lib/supervisor/` package is stdlib-only, acyclic, and forbidden from
importing the orchestrator package (enforced by
`tests/supervisor/test_module_layout.py`); the endpoint tables in
`lib/supervisor/endpoints.py` explicitly forbid execution verbs
(`_EXECUTION_VERB_NAMES`, `dispatcher_executes_repo_code()`). The OpenCode
server (`opencode serve`) exposes a loopback HTTP+SSE API:
`GET /global/health` (version), `POST /session`, `GET /session/:id`,
`POST /session/:id/message` and `POST /session/:id/prompt_async`,
`GET /session/:id/message`, `POST /session/:id/abort`, and an SSE event
stream. The budgets change defined the supervisor-primary reserve/reconcile
primitive but wired no call site, deferring that to this change.

## Goals / Non-Goals

**Goals:**

- A stdlib-only bridge module that drives a headless OpenCode server session
  through the documented five-operation API, version-checked before first use.
- Service-owned session lifetime: launch in the worker domain, adopt by lookup
  after restart, interactive attach via the registration-time linkage.
- Identity-first prompting over the action journal: request and action ids
  durable before any prompt side effect; lost-ack recovery by lookup.
- Events-as-hints semantics with authoritative polling as the only truth path.
- Bounded reconnect briefings composed from the authority store and ledger.
- Supervisor-primary usage routed through the existing budget boundary.

**Non-Goals:**

- Non-OpenCode session bridges (the contract is documented so others can bind
  later; only the OpenCode binding ships).
- Agent allowlists, per-role tool contracts, and the supervision skill
  (`enforce-supervised-agent-contracts`).
- Lifecycle registration commands, the acceptance stage, incident repair, and
  the watchdog.
- Any ledger schema migration, and any change to the direct-dispatch path for
  non-supervised runs.

## Decisions

### D1. One new `lib/supervisor/session_bridge.py` module owns the bridge

The bridge lives in the supervisor runtime package next to the ledger,
budgets, and broker it integrates with: `session_bridge.py` exposes the
documented session API (create, prompt, result-schema, lookup, abort), the
version capability check, the events-as-hints consumer, and the briefing
composer. It obeys the package's existing discipline — stdlib-only, importable
without side effects, no imports of `lib.orchestrator` or other runtime
packages — so `tests/supervisor/test_module_layout.py` keeps passing. The
service host in `lib/orchestrator/supervision.py` (which may import
`lib.supervisor`) owns the driving loop: it calls the bridge, owns session
lifetime, and performs adopt-by-lookup on boot.

Alternatives considered: placing the bridge in `lib/orchestrator/` (rejected —
the service owns session lifetime, and the bridge needs the ledger and budget
primitives that live in `lib.supervisor`; orchestrator placement would invert
the allowed import direction); a new top-level package (rejected — the
existing installer copies `lib/supervisor/` wholesale, so a new package would
require installer surgery for no contract benefit).

### D2. Loopback HTTP to `opencode serve`, behind a documented, version-checked subset

The bridge speaks to a headless `opencode serve` instance over loopback HTTP
using stdlib `http.client`; the SSE stream is consumed with a minimal
`text/event-stream` line parser. The bridge depends only on the documented
subset: `GET /global/health` (version capability check), `POST /session`
(create), `POST /session/:id/prompt_async` (prompt),
`GET /session/:id/message` plus `GET /session/:id` (lookup and authoritative
poll), `POST /session/:id/abort` (abort), and the event stream (hints only).
The result-schema — the typed result the bridge returns for a prompt — is
defined in `core/plan-supervision.md` and parsed from polled message state.

Before any session operation, the bridge queries the server version and
compares it against the supported range recorded in the contract doc; any
mismatch (or an unreachable health endpoint) fails closed with a named
unsupported-version error. This is the honest answer to API drift: the bridge
never silently hopes the server matches.

Alternatives considered: shelling out to `opencode run` per prompt (rejected —
one-shot processes provide no session continuity, so reconnect and briefing
would be impossible); taking a dependency on the official OpenCode SDK
(rejected — the supervision package is stdlib-only by contract, and a
JavaScript SDK cannot run inside the Python service); treating the whole
OpenAPI surface as fair game (rejected — an undocumented dependency surface
makes the version check meaningless).

### D3. The service owns session lifetime; the session runs in the worker domain

The service host launches the job's headless server through the authenticated
restricted-process launcher established by the authority boundary change — not
through a new endpoint verb, keeping the endpoint tables' no-execution
contract intact. The server binds a job-specific loopback address; its process
identity and the session identity are journaled on the dispatch record, so the
existing fencing machinery can tell a live server from a recycled PID. On
service restart the host first performs a lookup against the recorded session
identity and adopts the live session; only when lookup shows the session is
gone does it launch a replacement and compose a fresh briefing. The
registration-time primary session linkage (server address + session id) is
what an operator's interactive chat uses to start or attach to the same
managed session.

Alternatives considered: running the headless server under the service
identity (rejected — violates the archived contract that every model session,
including the frontier primary, runs in the worker domain); spawning a fresh
server per prompt (rejected — defeats session continuity and makes costs and
state unobservable across prompts).

### D4. Request identity is journaled before the prompt and discoverable after it

Prompts are serialized per session: at most one in flight, which keeps
attribution unambiguous. Before the prompt request is issued, the bridge
commits the action intent with a generated request identity in its detail, and
embeds the same identity as a machine-readable marker in the prompt payload.
A lost acknowledgement is then resolvable without re-prompting: lookup polls
the authoritative message list and matches the marker, recovering whether the
prompt is in flight or complete, and reconciles the existing action. A pending
poll is an observation, not a resolution: until a positive terminal result is
observed the action stays in the session's one-in-flight guard and no second
prompt is issued, whether the marker was discovered (marker-confirmed in
flight) or not observed at all. The result-schema carries `marker_found` so
"marker confirmed" and "no observation" are not conflated; an unobservable
prompt retains its reservation as unknown consumption. A second prompt for the
same action is never issued against an unreconciled in-flight one; replay
follows the journal's deduplicate-and-re-observe rule.

Alternatives considered: relying on the server's message id returned in the
acknowledgement (rejected — that id is exactly what a lost ack denies us);
re-prompting on any uncertain launch (rejected — double-prompt risk is
precisely the failure mode the request identity exists to prevent).

### D5. Events accelerate polling; polling is the truth

The SSE consumer never records outcomes. An event hint only schedules or
accelerates an authoritative poll of the session and message state; the poll —
with bounded backoff — is the sole path to terminal results, usage figures,
and the typed result-schema. Lost events, duplicate deliveries, out-of-order
arrival, and streams that cannot replay a gap all converge on the same poll,
so no event-channel failure mode can fabricate, drop, or double-apply an
outcome. Duplicates are recognized by message/part identity against the
journaled dispatch before any evidence or billing is recorded.

Alternatives considered: trusting the event stream as the outcome source
(rejected — a dropped or reordered stream would silently corrupt the journal);
requiring server-side event replay after reconnect (rejected — the contract
must hold against servers that do not replay).

### D6. Briefings are composed from authority plus ledger, explicitly bounded

The briefing composer builds the prompt context from durable state: the
broker's authority state (pending gates, receipts), the ledger's job record
and plan snapshot reference, active and unreconciled uncertain actions
(rendered as blocking state, never summarized away), budget and reservation
state, and incident history including previous failed remedies. Composition
follows a documented bounding rule: blocking items are always retained in
full, and overflow is shed from the oldest non-blocking detail first. An
adopted session receives a bounded re-brief (its server-side transcript is not
trusted as the sole context source); a replacement session receives the full
bounded briefing. The transcript alone is never the briefing.

Alternatives considered: transcript-only replay (rejected — it re-injects
whatever confused the prior session and carries no authority or budget truth);
unbounded context injection (rejected — cost and attention blowup against a
cheap-session design goal).

### D7. Supervisor-primary usage crosses the existing budget boundary

Each primary prompt reserves budget for the `supervisor` role through the
existing reservation primitive before the prompt side effect, and reconciles
observed usage (from the polled result's usage payload, recorded as evidence)
through the same boundary as stage dispatches. Unknown or interrupted usage
retains its reservation per the budgets contract; replays deduplicate by
dispatch identity so a recovered prompt is never double-billed. This change
wires the call site the budgets change deliberately left open; it introduces
no second accounting path.

Alternatives considered: accounting the primary outside the job budgets
(rejected — the plan requires all model usage, primary included, under the
total budget with the supervisor allowlist-exempt but budget-counted).

### D8. A loopback fake server fixture proves the contract without network or models

`tests/supervisor/test_session_bridge.py` implements the documented API subset
on a stdlib `http.server` in a thread, with fault knobs: version mismatch,
accept-then-drop-ack, duplicate and out-of-order event injection, stream
disconnect without replay, and slow terminal state. Real local subprocesses
stand in for the headless server where process identity matters; model inputs
are faked. No external network, paid model, or global install is touched —
the same test policy the fault-injection change enforces. Fixture style
follows the existing inline pattern (threaded socket servers from the broker
tests, the `_FakeClock` rebinding pattern from the ledger contract tests).

## Risks / Trade-offs

- [OpenCode server API drift breaks the bridge after an opencode upgrade] →
  The version capability check fails closed with a named error before any
  session operation, and the supported range is recorded in
  `core/plan-supervision.md` so the failure is diagnosable and the fix
  (verify, then extend the range) is explicit.
- [Half-open SSE connections look alive while delivering nothing] → Events
  are hints only; the bounded-backoff poll is the truth path, so a dead stream
  degrades to polling latency rather than a stalled job.
- [A leaked headless server keeps a session alive after job cancellation] →
  The server process identity is journaled and fenced; drain/cancel aborts
  through the bridge, and adopt-by-lookup on restart re-establishes ownership
  of anything that outlived the service.
- [The prompt-payload request marker pollutes model context] → The marker is
  a single machine-readable line; the alternative (undiscoverable in-flight
  prompts) is a correctness failure, not a cosmetic one.
- [Briefing bounding drops context the primary needed] → Blocking items
  (uncertain actions, pending gates) are never shed; only old non-blocking
  detail is, and the full state remains queryable through the service tool.
- [Serializing prompts per session adds latency] → The primary is a
  single-owner planning session, not a fan-out worker pool; correctness of
  attribution outranks prompt pipelining.

## Migration Plan

No ledger schema migration: request identity rides in the action intent detail
and evidence payloads of the existing journal tables. Deployment is the
existing whole-directory installer copy of `lib/supervisor/`; the maintainer
re-runs `install.sh --global --verify` after merge per the repo's deploy
discipline. The bridge is inert for unregistered runs, so rollback is simply
not registering supervised jobs; no state conversion is needed in either
direction.

## Open Questions

- The exact supported server version range is pinned at implementation time
  against the operator's installed `opencode serve`, then recorded in
  `core/plan-supervision.md`. The check mechanism, failure mode, and doc
  location are fixed by this design; only the range value is deferred.
