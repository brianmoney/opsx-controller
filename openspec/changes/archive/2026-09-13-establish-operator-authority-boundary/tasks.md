# Tasks: establish-operator-authority-boundary

## 1. Authority backend module (`lib/supervisor/authority.py`)

- [x] 1.1 Create the module skeleton following the supervisor-package
  discipline (stdlib only, concern-named, no imports of other runtime
  packages; module-object reference to `lib.supervisor.ledger` for the
  trusted-location check), with named errors `AuthorityError`,
  `UnsupportedHostError`, and `ActivationProbeError`
- [x] 1.2 Define the three-principal model (operator, service, worker) as
  data: each principal's name/uid resolution, and the distinctness rule —
  the gate rejects any configuration where operator, service, and worker
  are not three distinct OS identities
- [x] 1.3 Implement pure, unprivileged, side-effect-free capability
  detection returning `available` / `unprovisioned` / `unsupported` with
  reasons: Linux platform, peer-credential support, principal existence and
  distinctness, and service-owned state location resolving under the
  ledger's trusted-location rule; detection creates nothing and writes
  nothing
- [x] 1.4 Implement `require_authority_backend(...)`: composes detection
  into the single fail-closed gate, raising `UnsupportedHostError` when the
  backend is unavailable, never substituting a weaker posture and never
  provisioning
- [x] 1.5 Implement the enforcement decision function used by fixtures and
  the probe: given a target path's real `stat` data and a worker
  principal's uid/gids, decide whether a worker-domain write would be
  denied (pure function, no privilege required)
- [x] 1.6 Validate the authority store as an explicit regular file (never its
  parent directory): canonicalize before validation, require service ownership
  and a worker-denying mode, and validate the whole mutable parent chain so a
  worker-writable ancestor cannot replace the protected file
- [x] 1.7 Extend the denial decision to POSIX ACLs: decode the kernel-layout
  `system.posix_acl_access` xattr, apply kernel precedence with the mask, and
  fail closed on an ACL that is present but unreadable or structurally
  malformed rather than falling back to the mode bits

## 2. Endpoint split (`lib/supervisor/endpoints.py`)

- [x] 2.1 Create the module skeleton under the same package discipline,
  with named errors `EndpointError` and `PeerCredentialError`
- [x] 2.2 Implement Unix-domain-socket accept plumbing with `SO_PEERCRED`
  peer verification: the operator endpoint accepts only the configured
  operator principal and closes a mismatched peer before reading any
  request; report peer lookup failure as `PeerCredentialError`
- [x] 2.3 Implement the disjoint dispatch tables: the operator endpoint
  exposes the operator verb set, the worker-actions endpoint exposes only
  the scoped job-service verbs, and no shared handler is reachable from
  both; assert no operator credential material exists on the worker side
  (no token/capability file mechanism at all)
- [x] 2.4 Add `dispatcher_executes_repo_code()`: a check, over the dispatch
  tables, that no verb or handler reaches a process-execution primitive, so
  repository-controlled code can never execute as the service identity; the
  tables are an injection seam so the check can be proven against an unsafe
  handler

## 3. Activation probe

- [x] 3.1 Implement the probe in `lib/supervisor/authority.py`: spawn a real
  subprocess under the worker principal (via the provisioned switch
  mechanism discovered from the environment, e.g. `setpriv`/`runuser` or a
  provisioned helper) that attempts to open the authority-store path for
  writing
- [x] 3.2 Map outcomes: `EACCES` → probe passes; a successful write, a
  spawn failure, or any indeterminate result → probe fails with
  `ActivationProbeError`; the probe is mandatory on every enablement path
  and fixture simulation never substitutes
- [x] 3.3 Authenticate the restricted-spawn launcher: resolve only from trusted
  system directories (never the ambient `PATH`), require trusted ownership in a
  non-worker-writable, ACL-aware chain, and canonicalize the path before it is
  both validated and executed so a symlink repoint cannot interpose a wrapper
- [x] 3.4 Require verifiable execution evidence: the child proves its effective
  uid and the real `open` result bound to a fresh per-invocation nonce, and runs
  in Python isolated mode with a scrubbed environment so startup hooks cannot
  forge the evidence; forged, replayed, or unprovable evidence fails closed

## 4. CLI wiring

- [x] 4.1 Create `lib/orchestrator/cmd_supervise.py` owning the `supervise`
  namespace handlers, importable without side effects per the command-module
  discipline
- [x] 4.2 Register the `supervise` namespace with subparsers in
  `orchestrator/opsx-plan.py` (the `models` group pattern) and delegate to
  the new module
- [x] 4.3 Implement `opsx-plan supervise status`: read-only capability
  report printing `available` / `unprovisioned` (with the manual
  provisioning pointer) / `unsupported` (with reasons); exits 0 in all cases
- [x] 4.4 Implement `opsx-plan supervise probe`: runs the fail-closed gate —
  exits non-zero naming `UnsupportedHostError` on an unsupported host,
  otherwise runs the activation probe and reports pass, or fails with
  `ActivationProbeError`; neither subcommand provisions anything
- [x] 4.5 Confirm `doctor`, `status`, `logs`, and `report` acquire no
  boundary dependency (no code change expected); cover in 6.6

## 5. Documentation

- [x] 5.1 Extend `core/plan-supervision.md`: record the selected backend
  (Linux isolated principals, local OS owner as trust root), the
  three-principal model with the primary confined to the worker domain, the
  operator/worker endpoint split with peer-credential authentication and no
  token material, trusted asset placement with the repo copy untrusted and
  hooks/tests executing in the worker domain, the mandatory activation
  probe, fail-closed unsupported-host behavior, and the rejected
  alternatives (`--human` flag, TTY check, worker-environment token,
  same-UID `chmod`) with why each is insufficient; update the
  trusted-location section's note that defers this boundary to point at the
  new section
- [x] 5.2 Document the `supervise` namespace in
  `docs/opsx-plan-operator-workflow.md`: the capability report, the named
  unsupported-host error, fail-closed refusal with no downgrade and no
  automatic provisioning, and the manual provisioning pointer

## 6. Tests (`tests/supervisor/test_authority_boundary.py`)

- [x] 6.1 Detection fixtures: simulated supported, unprovisioned, and
  unsupported hosts (monkeypatched platform/principal facts) produce the
  correct status and reasons, with no filesystem or account side effects;
  collapsed-principal configurations are rejected
- [x] 6.2 Fail-closed gate: `require_authority_backend` raises the named
  `UnsupportedHostError` on unsupported/unprovisioned fixtures, substitutes
  no weaker posture, and provisions nothing
- [x] 6.3 Worker-domain write denial fixture: the enforcement decision
  function denies a fixture worker principal against a real fixture
  service-owned directory's `stat` data and permits the service principal
- [x] 6.4 Endpoint split fixtures: over a real loopback socketpair, the
  peer-credential check accepts the matching principal and denies a
  mismatched one before any request is read; the operator verb set is
  unreachable on the worker-actions endpoint and vice versa; no operator
  credential material exists on the worker side
- [x] 6.5 Activation probe: outcome mapping (EACCES → pass; success, spawn
  failure, or indeterminate → named failure); `opsx-plan supervise probe`
  exits non-zero with `UnsupportedHostError` on an unsupported fixture host
  and never provisions; `supervise status` reports and exits 0
- [x] 6.6 Diagnostics stay boundary-free: `doctor`, `status`, `logs`, and
  `report` run on an unsupported-host fixture exactly as for legacy runs
- [x] 6.7 Real restricted-process smoke test, gated on the platform backend
  being available (Linux plus a usable restricted-spawn mechanism and a
  distinct provisioned principal from the environment): spawn a real
  worker-principal subprocess attempting the authority-store write and
  assert the kernel denies it; skip with an explicit reason otherwise, per
  the no-provisioning test policy
- [x] 6.8 CLI registration and status branches: drive `opsx-plan supervise
  status`/`probe` through the real argparse entrypoint (subprocess) proving
  the namespace is registered and the exit codes hold, and cover the
  supported-host `available` and `--json` status branches of
  `cmd_supervise_status`
- [x] 6.9 Repo-execution check: assert the shipped dispatch tables have no
  execution primitive and that the check detects a deliberately injected
  unsafe handler
- [x] 6.10 Frontier-primary fixture: the primary model session is represented
  by the worker principal — it is denied the operator endpoint before any
  request is read, cannot reach operator verbs on the worker endpoint, and a
  configuration that would give it the service identity is refused by
  detection and the gate
- [x] 6.11 Import side-effect freedom for `cmd_supervise` as for the other
  extracted command modules

## 7. Validation

- [x] 7.1 Run `python3 -m unittest discover -t . -s tests` from the
  repository root — all tests pass, including the existing supervisor
  module-layout checks against the new modules
- [x] 7.2 Run `node tests/opencode/test-opsx-usage-emitter.js` — passes
- [x] 7.3 Run `openspec validate establish-operator-authority-boundary
  --strict` — passes
