# Proposal: establish-operator-authority-boundary

## Why

Durable plan supervision requires that operator-only approval be **genuinely
inaccessible** to model sessions: the plan's carried-forward semantics reject a
`--human` flag, a TTY check, a token in the worker environment, and a same-UID
`chmod` scheme as insufficient, because any of those can be reached by the very
model processes they are meant to exclude. The archived
`define-supervision-ledger-contract` fixed the trusted-location path semantics
and explicitly deferred the boundary itself: "The principal-level boundary —
running supervision components under an isolated OS principal that cannot write
the worktree — is owned by the later authority-boundary change." This is that
change. It selects, documents, and demonstrates a viable isolation backend —
the local OS owner as trust root with Linux isolated principals as the
baseline — and refuses to enable supervision, fail closed with a named error,
on any host that cannot provide it. There is no supervision security posture
weaker than the host can actually enforce.

## What Changes

- Adopt the narrow trust model: the local OS owner is the trust root, and
  Linux isolated principals are the baseline backend. The supervision service
  runs under a trusted OS identity; **every** model session, including the
  frontier primary, runs in the constrained worker domain, so the primary is
  never a privileged daemon.
- Split the service surface into a separate operator endpoint authenticated by
  OS peer credentials and a restricted worker-actions endpoint. Operator
  credentials are never exposed to a model; the worker endpoint carries no
  operator authority.
- Protect service code, configuration, the supervisor ledger, the protected
  job policy, and the manifest snapshot outside the worktree, treating the
  editable repo copy as untrusted. Repo hooks, tests, and commands execute in
  the worker domain, never in the privileged service; no endpoint verb reaches
  an execution primitive, so repository-controlled code cannot run as the
  service.
- Validate the authority store as an explicit service-owned regular file:
  canonicalize before validation, deny the worker a write on the file and its
  whole mutable parent chain, and evaluate POSIX ACL grants (failing closed on
  an unreadable or malformed ACL), so ownership and mode bits alone cannot be
  gamed by a named ACL.
- Authenticate the restricted-process launcher the probe uses — trusted
  directories only, trusted ownership, canonicalized before it is both checked
  and executed — and require the probe child to report verifiable execution
  evidence (effective uid, real `open` result, fresh nonce) from a scrubbed,
  isolated interpreter, so forged or replayed evidence cannot satisfy the gate.
- Add backend capability detection plus a mandatory activation probe, with
  fixtures asserting detection, fail-closed refusal, and worker-domain denial
  of writes to the authority store, and a real restricted-process smoke test
  when the platform backend is available.
- Add the `opsx-plan supervise` namespace. Its first surface reports backend
  capability and refuses to enable supervision when the backend is
  unavailable, exiting with a named unsupported-host error. There is no silent
  downgrade to a weaker isolation posture. Provisioning of accounts and the
  service is manual; this change provisions nothing automatically.
- Keep the independent diagnostics (`doctor`, `status`, `logs`, `report`)
  available without the boundary: a host that cannot isolate can still run
  legacy unsupervised plans and inspect them.
- Record the selected backend and the rejected alternatives (`--human` flag,
  TTY check, worker-environment token, same-UID `chmod`) in
  `core/plan-supervision.md`, extending the trusted-location section with the
  principal-level boundary it deferred.
- Add `tests/supervisor/test_authority_boundary.py` covering backend
  detection, fail-closed refusal with the named unsupported-host error,
  worker-domain write denial under the fixture, the operator/worker endpoint
  split, the activation probe, the store-file/parent-chain/ACL contract, the
  authenticated launcher and probe evidence, the no-repo-execution check, the
  frontier-primary confinement fixture, and real CLI registration of the
  `supervise` namespace.

Out of scope (unchanged by this change): enforcing individual approvals
(`enforce-broker-mediated-approvals` does that on top of this boundary), the
session bridge, budgets, the watchdog, and automatic account or service
provisioning. Security claims rest on the real backend plus the
restricted-process smoke test, not on fixtures alone.

## Capabilities

### New Capabilities

(None.)

### Modified Capabilities

- `durable-plan-supervision`: adds the operator authority boundary — the
  trust-root model, the isolated-principal backend selection with fail-closed
  detection, the trusted-service vs. worker-domain separation (including the
  frontier primary running in the worker domain), the operator endpoint
  authenticated by OS peer credentials vs. the restricted worker-actions
  endpoint, the protection of service code/configuration/ledger/policy/
  manifest snapshot outside the worktree with the repo copy treated as
  untrusted, the mandatory activation probe, and the contract documentation
  recording the selected backend and rejected alternatives.
- `plan-operator-cli`: adds the `opsx-plan supervise` namespace and its
  backend-capability report, the named unsupported-host error and fail-closed
  refusal when the backend is unavailable, the manual-provisioning stance, and
  the guarantee that existing diagnostics remain available without the
  boundary.
- `orchestrator-module-layout`: adds the requirement that the authority
  boundary machinery lives in concern-named `lib/supervisor/` modules
  importable without side effects, with backend detection operable in the
  worker domain so the CLI can report capability without any privileged
  operation.

## Impact

- **Code:** new `lib/supervisor/` module(s) for the authority boundary
  (backend detection, capability report, endpoint plumbing, activation probe);
  `orchestrator/opsx-plan.py` registers the `supervise` namespace and
  delegates to a new `lib/orchestrator/` command module; the ledger's
  trusted-location checks are reused, not changed.
- **Docs:** `core/plan-supervision.md` gains the trust model, the selected
  backend, the rejected alternatives, the endpoint split, and the worker-domain
  confinement rules; operator-facing docs note the fail-closed
  unsupported-host behavior and manual provisioning.
- **Tests:** new `tests/supervisor/test_authority_boundary.py`; module-layout
  discipline checks extend to the new modules mechanically.
- **Dependencies:** builds on the accepted supervision contract from
  `define-supervision-ledger-contract` (archived 2026-09-12). No new runtime
  dependencies; stdlib only; Linux isolation uses OS facilities, not a new
  package.
- **Compatibility:** legacy unsupervised runs are unchanged and never require
  the boundary. The one intentional new behavior is that enabling supervision
  is refused, fail closed, on a host without a supported isolation backend.
- **Validation:** `python3 -m unittest discover -t . -s tests`, `node
  tests/opencode/test-opsx-usage-emitter.js`, and `openspec validate
  establish-operator-authority-boundary --strict` must pass.
