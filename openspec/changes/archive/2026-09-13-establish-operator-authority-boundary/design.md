# Design: establish-operator-authority-boundary

## Context

See proposal.md for motivation. The load-bearing facts about the current
code:

- `lib/supervisor/ledger.py` owns the trusted-location rule (canonicalize,
  refuse any path with a `.opsx-plan/` or `.git` ancestor) and states in its
  contract that "the principal-level boundary … is owned by the later
  authority-boundary change; this contract fixes the path semantics that
  boundary enforces on top of". This is that change.
- `lib/supervisor/` currently holds `__init__.py`, `clock.py`, `ledger.py`,
  and `model_policy.py`; the package discipline is stdlib-only, no imports of
  other runtime packages, cross-module references through the module object.
  The installer deploys the package wholesale (`cp -R` in
  `scripts/install-orchestrator.sh`), so new modules need no installer
  change.
- The CLI registers all subcommands in `orchestrator/opsx-plan.py` and
  delegates self-contained operator commands to `lib/orchestrator/cmd_*.py`
  modules (the `models` group shows the nested-namespace pattern).
- No code today creates OS principals, opens privileged sockets, or checks
  peer credentials; supervision enablement does not exist yet (the lifecycle
  change adds registration later).
- Test policy: local loopback servers, real local subprocesses, and
  temporary install sandboxes are permitted; no account creation, no daemon
  provisioning, no external network in automated checks.

## Goals / Non-Goals

**Goals:**

- One selected, documented isolation backend — Linux isolated principals —
  with a narrow trust model: local OS owner as trust root, three distinct
  principals (operator, trusted service, worker).
- A fail-closed capability gate every enablement path must pass: pure
  unprivileged detection plus a mandatory activation probe, with a named
  unsupported-host error and no silent downgrade.
- The operator/worker endpoint split demonstrated with real sockets and
  kernel-checked peer credentials, with no operator credential ever present
  in the worker domain.
- Trusted placement of service code, configuration, ledger, policy, and
  manifest snapshot outside the worktree, with the repo copy treated as
  untrusted input.
- Fixtures that prove the enforcement decision logic everywhere, plus a real
  restricted-process smoke test where the platform backend exists.

**Non-Goals:**

- Enforcing individual approvals or mediating commands
  (`enforce-broker-mediated-approvals`), the session bridge, budgets, the
  watchdog, job registration and lifecycle (`add-supervised-plan-lifecycle`).
- Automatic provisioning of accounts or service units; non-Linux platforms
  (they report unsupported and fail closed).
- Spawning or confining actual model sessions (the bridge/lifecycle changes
  place sessions into the worker domain; this change proves the domain
  exists and gates enablement on it).

## Decisions

### 1. Three principals: operator, trusted service, worker — Linux UIDs are the boundary

The baseline backend is ordinary Linux user isolation:

- **Operator principal** — the human's own login UID. Only it may invoke the
  operator endpoint.
- **Service principal** — a dedicated, manually provisioned OS user (e.g.
  `opsx-supervisor`) that owns the service code copy, configuration, the
  supervisor ledger directory, the protected job policy, and the manifest
  snapshot, all with owner-only permissions.
- **Worker principal** — a dedicated, manually provisioned unprivileged OS
  user (e.g. `opsx-worker`) under which every model session runs, including
  the frontier primary. One shared worker principal per host is the baseline;
  per-job principals are a possible later hardening, not a requirement.

The kernel enforces the boundary through filesystem ownership/modes and
peer credentials — mechanisms a model session cannot argue with, unlike the
rejected application-level checks.

Alternatives considered:

- **Same-UID conventions (chmod, group bits, environment tokens, `--human`
  flags, TTY checks)** — rejected by the plan and recorded in the contract:
  anything the worker process shares a principal with, it can reach.
- **Containers / namespaces as the required backend** — stronger in some
  axes but a heavier provisioning story and not universally available;
  acceptable later as an *additional* backend behind the same capability
  gate, not the baseline.
- **seccomp/Landlock-only self-restriction** — a process that restricts
  itself can be subverted by any code it execs before restricting, and it
  still shares the operator's UID; useful defense-in-depth for workers
  later, never the authority boundary.
- **setuid helper** — concentrates privilege in a binary whose every code
  path must be perfect; a dedicated service principal achieves the same
  separation with the kernel doing the work.

### 2. Two Unix domain sockets; authentication is kernel peer credentials, not tokens

The service exposes:

- **Operator endpoint** — a Unix domain socket in a service-owned directory
  (mode `0700`, owned by the service principal) with an ACL narrowing
  connect permission, and every accepted connection verified with
  `SO_PEERCRED` against the configured operator principal. A mismatched peer
  is closed before any request is read.
- **Worker-actions endpoint** — a separate socket the worker principal can
  reach, serving only the scoped job-service verbs; the operator-only verb
  set is unreachable there by construction (separate dispatch table, not a
  flag on shared handlers).

There is no bearer token, capability file, or environment variable that
could leak into a worker: authentication is the kernel-reported peer UID.
`SO_PEERCRED` is Linux-specific, which is fine — detection reports other
platforms unsupported and the gate fails closed. In-repo fixtures use
loopback socketpairs to prove the accept/check/deny logic; cross-UID
acceptance is proven by the conditional smoke test.

Neither endpoint verb nor handler reaches a process-execution primitive: the
privileged service executes no repository-controlled code, so repo hooks,
tests, and commands cannot run as the service. `endpoints.dispatcher_executes_repo_code()`
makes that property assertable — a test injects an unsafe handler and proves
the check catches it — rather than leaving "the verbs never accept repo paths
to execute" implied by the handler bodies.

### 3. Trusted assets are installed copies owned by the service principal; the repo is data

The privileged service never loads code or configuration from the writable
checkout. The existing installer path already copies `lib/` to an installed
location; the supervision service runs from that installed copy, re-owned to
the service principal with owner-only write. Configuration, the ledger, the
policy, and the manifest snapshot live in a service-owned state directory
outside the worktree under the ledger's existing trusted-location semantics
— this change adds the *principal* enforcement on top of the path rule the
ledger contract fixed. Repository content (hooks, tests, scripts, the
editable code copy) is untrusted input: anything repo-controlled executes in
the worker domain, and the service treats repo paths purely as data to hash
and snapshot.

The store is validated as an **explicit regular file**, never its parent
directory, and the target is canonicalized (symlinks and `..` resolved) before
validation. Detection requires the file to be service-owned and to deny the
worker a write, and it validates the whole mutable parent chain up to the
filesystem root so a worker-writable ancestor cannot replace the protected
file (or a parent symlink) after the probe. Because mode bits cannot express a
*named* POSIX ACL grant, the denial decision also decodes
`system.posix_acl_access` (the real little-endian wire layout) and applies
kernel precedence with the mask; an ACL that is present but unreadable or
malformed fails closed rather than falling back to the mode bits.

### 4. Detection is pure, unprivileged, and side-effect free

`lib/supervisor/authority.py` computes a capability report from observable
host facts only: platform is Linux, `/proc` peer-credential support is
present, the configured service and worker principals exist and are
distinct from each other and from the operator, and the service-owned state
location resolves under the trusted-location rule. Detection never creates
accounts, never installs units, never writes the authority store, and never
requires privilege — so `opsx-plan supervise status` works for any user on
any host and reports `available`, `unprovisioned` (backend supported but
prerequisites missing, with the manual provisioning pointer), or
`unsupported`.

### 5. The activation probe is a real write attempt that must fail

Detection answers "could this host isolate?"; the probe answers "does the
isolation actually hold right now?". The probe spawns a real subprocess
under the worker principal (via the provisioned switch mechanism — e.g. the
operator-run service helper, `setpriv`, or equivalent) and has it attempt to
open the authority-store path for writing. Expected result: `EACCES`. Any
other outcome — success, an inability to spawn the restricted process, an
indeterminate result — is a probe failure reported with a named error, and
supervision is not enabled. The probe is mandatory at enablement time;
fixture simulation is never accepted as a substitute on a real enablement
path.

The switch mechanism is itself trusted base: the launcher is resolved only
from a fixed list of trusted system directories (never the ambient `PATH`),
must be a regular executable owned by the trust root or the service principal
in a non-worker-writable chain (ACL-aware, like the store parents), and its
path is canonicalized before it is both validated and executed, so a worker
cannot repoint a pre-canonical spelling at a wrapper between the two.

Acceptance rests on evidence the child reports, not its exit status alone: the
child proves its effective uid and the real `open` result, bound to a fresh
per-invocation nonce. It runs in Python isolated mode (`-I -S`) with a
scrubbed environment, so `PYTHONPATH`/`sitecustomize`/shell startup hooks
cannot forge evidence, and replayed or pre-baked evidence is rejected.

### 6. Enablement fails closed through one shared gate

One function, `require_authority_backend(...)` in
`lib/supervisor/authority.py`, composes detection and (for enablement
paths) the probe, raising the named `UnsupportedHostError` /
`ActivationProbeError`. The CLI's enablement surface and, later, job
registration and service activation, all call this gate — so there is
exactly one place where a weaker posture could accidentally be introduced,
and this change tests it directly.

### 7. CLI: `supervise status` reports; `supervise probe` demonstrates the gate

The `supervise` namespace registers in the entrypoint with subparsers (the
`models` group pattern) and delegates to a new
`lib/orchestrator/cmd_supervise.py`:

- `opsx-plan supervise status` — read-only capability report (available /
  unprovisioned / unsupported with reasons); exits 0 in all cases, including
  unsupported, because it only reports.
- `opsx-plan supervise probe` — runs the fail-closed gate: on an unsupported
  host exits non-zero naming `UnsupportedHostError`; on a provisioned host
  runs the activation probe and reports pass/fail with the named error on
  failure. This is this change's concrete "refuses to enable" surface; the
  lifecycle change's registration reuses the same gate.

`doctor`, `status`, `logs`, and `report` are untouched and gain no boundary
dependency.

### 8. Tests split into everywhere-fixtures and a conditional real smoke test

`tests/supervisor/test_authority_boundary.py`:

- **Everywhere (fixtures):** detection on a simulated supported/unsupported
  host (monkeypatched platform/principal facts); fail-closed refusal with
  the named error and proof of no downgrade/provisioning side effects;
  worker-domain write denial evaluated by the enforcement decision function
  against real `stat` data (a fixture service-owned dir vs. a fixture
  worker uid/gid — pure, no root needed); the endpoint split over a real
  loopback socketpair proving the peer-check accept/deny logic and the
  disjoint dispatch tables; the activation-probe result mapping (EACCES →
  pass, anything else → named failure).
- **Conditional (real smoke test):** when the platform backend is available
  (Linux plus a usable restricted-spawn mechanism and distinct provisioned
  principal, discovered via the environment), spawn a real worker-principal
  subprocess that attempts the write and assert the kernel denies it.
  Skipped with an explicit reason otherwise, per the plan's "when the
  platform backend is available" and the test policy's no-provisioning rule.

## Risks / Trade-offs

- [Provisioning needs root, so automated checks can never exercise the real
  cross-UID denial on most hosts] → Fixtures prove the decision logic
  everywhere; the conditional smoke test proves the kernel case where a
  provisioned principal exists; enablement requires the real probe, so an
  unverified host can never silently run supervised work.
- [`SO_PEERCRED` and the whole principal model are Linux-only] → Detection
  reports other platforms unsupported and the gate fails closed — the plan
  deliberately chooses no supervision over downgraded supervision.
- [Single-user hosts where operator, service, and worker would collapse
  into one UID] → Detection requires the three principals to be distinct;
  a collapsed configuration reports unprovisioned/unsupported and the gate
  refuses.
- [A future service code path could shell out to a repo-controlled script]
  → Contract rule plus code shape: the service treats repo paths as data
  only; the worker-domain execution rule is documented in
  `core/plan-supervision.md` and the endpoint verbs never accept repo paths
  to execute.
- [Model sessions today run as the operator's own UID (e.g. an interactive
  opencode session), which the boundary does not yet confine] → Explicit:
  this change proves the boundary and gates enablement; the bridge and
  lifecycle changes place sessions under the worker principal, and
  supervision stays unenableable until the probe passes.
- [One shared worker principal means co-tenant jobs could see each other]
  → One supervised job per worktree and broker-scoped authority bound the
  blast radius today; per-job principals remain available as later
  hardening without changing this contract.

## Migration Plan

No data migration and no behavior change for legacy runs. New modules deploy
through the existing wholesale package copy; the maintainer reinstall step
(`bash install.sh --global --verify`) picks them up. The ledger schema is
untouched (no version bump). Rollback is a git revert plus reinstall; a host
that never enables supervision observes no difference.

## Open Questions

None that change the specs or the task breakdown. The concrete account names
and provisioning commands are host-specific and belong to the provisioning
documentation rather than this contract; the capability report points
operators at that documentation when it reports `unprovisioned`.
