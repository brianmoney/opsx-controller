# Design: add-supervision-service-packaging

## Context

See `proposal.md` — Why for motivation. The current state that shapes this
design:

- The service runtime already exists and is proven:
  `lib/orchestrator/supervision.py::open_service_host` boots the host and
  `ServiceEndpointHost.serve_forever` (`lib/orchestrator/supervision.py:1415`)
  runs the long-lived loop; `opsx-plan supervise serve` and `supervise
  watchdog` (`lib/orchestrator/cmd_supervise.py:92`, `:589`) already invoke it.
  Nothing packages that process for an OS service manager.
- The shared installer path is `scripts/install-orchestrator.sh`. It copies the
  runtime packages (`lib/supervisor` included, lines 65-69), installs
  `opsx-plan`/`opsx-run`/`opsx-watch-plan` (79-87), and installs data with
  `install -m 0644` (`plan-authoring.md`, 75-77). Every adapter installer
  delegates to it (`adapters/opencode/install.sh:131`), and the universal
  `install.sh` delegates to the adapters (`install.sh:144`).
- There are no systemd/service-unit artifacts anywhere in the repository, and
  no account provisioner. The authority boundary detects backend capability and
  runs the mandatory activation probe
  (`lib/supervisor/authority.py::detect_backend`, `run_activation_probe`,
  `require_authority_backend`), and its contract states that provisioning is
  manual (`core/plan-supervision.md:356`).
- `opsx-plan doctor` runs `run_doctor_checks`
  (`orchestrator/opsx-plan.py:4758`), which already includes the install
  staleness probes `_check_stale_install`/`_diff_supervisor_package`
  (`:4685`, `:4724`). It has no service probe.
- The hermetic test guard for supervision lives in the fault suite
  (`tests/supervisor/test_supervision_faults.py:78`), whose
  `FORBIDDEN_COMMAND_MARKERS` includes `systemctl`, `install.sh`, and
  `install-orchestrator.sh`. That guard is scoped to that suite; the new
  service suite installs into a temporary sandbox through the real installer
  with its own guard.
- The installer sandbox pattern is established in
  `tests/installer/test_installers.py` (temporary `HOME`, `_run_installer`,
  SHA-256 comparison, fake adapter mirror and fake service edges).

## Goals / Non-Goals

**Goals:**

- Package a Linux service for the existing supervision host: a versioned
  systemd user unit template plus a provisioning document, deployed through the
  shared installer path and installed disabled.
- Gate unattended activation on the existing mandatory activation probe and
  fail closed on unsupported hosts, with no account changes from installation.
- Report service/template, supervisor schema, and backend state through a
  read-only `opsx-plan doctor` check that never fails legacy operators.
- Prove the installed artifacts with a hermetic sandbox that installs, starts,
  kills, and restarts the real installed commands against a loopback fake API
  and a fake service manager, without daemon provisioning.

**Non-Goals:**

- Non-Linux service managers (launchd, Windows services), non-OpenCode session
  bridges, and multi-job-per-worktree support — all remain explicitly future
  work, fail-closed.
- Automatic activation, automatic account creation, or any privileged
  provisioning in an installer or a test.
- Changing the service host, the authority boundary, the ledger schema, the
  session bridge, or any existing command behavior.

## Decisions

### D1. Ship a unit template and provisioning document as installed data; the installer never touches the service manager

The installer deploys a versioned template and a provisioning document into the
installed runtime tree, exactly as it already deploys `plan-authoring.md` and
the sample pair. It does not write to any service-manager directory, does not
run `systemctl`, does not enable or start anything, and creates no accounts. The
documented activation step renders the template and enables the service after
the activation probe passes.

This is what "installed disabled by default" means here: the packaging is
deployed, the service is inert. Alternative considered: have the installer drop
a disabled unit into `~/.config/systemd/user/`. Rejected — it writes host
service-manager configuration automatically, which the boundary contract
reserves for the operator, it assumes a systemd user session that not every
Linux host has, and it would make the installer's effect depend on the host's
service manager rather than on a rendered template the operator controls.

### D2. The install target stays one shared source, extended in place

`scripts/install-orchestrator.sh` gains a small step that installs the template
and the provisioning document in both global and project modes, alongside the
existing data installs. Adapters and the universal installer inherit it by
delegation; no adapter installer gets service-specific logic. This preserves the
`universal-installer` delegation requirement and the identical-layout guarantee.

Alternative considered: a separate `scripts/install-supervision-service.sh`
invoked by each adapter. Rejected — it duplicates the delegation edge and risks
the adapters drifting.

### D3. A concern-named, read-only probe module owns service/schema/backend reporting

A new module, `lib/orchestrator/supervision_service.py`, owns the service
packaging paths and the read-only probe. `run_doctor_checks` calls it beside
`_check_stale_install`, and its result follows the existing
`(ok, label, remediation)` contract with the label special-case for an extended
detail dump. The probe reads the template/document presence, any installed unit
path, the supervisor ledger schema version via
`lib.supervisor.ledger.CURRENT_SCHEMA_VERSION` (only when a ledger is present),
and the backend capability status via `lib.supervisor.authority.detect_backend`.
It never enables, starts, writes, or provisions, and an unconfigured or
unsupported state is reported, not failed.

Alternative considered: a `lib/supervisor/` module. Rejected — the probe
composes installer paths, doctor output, and the backend report, so it belongs
to the orchestrator's command surface; `lib/supervisor` must stay importable
with no dependency on the orchestrator.

### D4. Activation is a documented operator step that reuses the existing fail-closed gate

The activation step is prose plus the existing
`require_authority_backend`/`run_activation_probe` gate; this change adds no new
authorization backend. The provisioning document names each manual step
(accounts, store ownership, template rendering, enable) and the probe each step
must pass. A host with no supported backend, no systemd user manager, or a
failing probe is refused with the existing named `UnsupportedHostError`, and no
weaker path is offered.

Alternative considered: an `opsx-plan supervise install-service` command that
automates rendering and enablement. Rejected for this pass — it would be an
automatic host-configuration change and a new privileged surface, which the
boundary contract explicitly keeps manual.

### D5. A fake service manager is a test seam, not a production backend

The service suite injects a lightweight fake service manager that records
enable/start/stop requests and models process lifetime, so the suite can prove
start/kill/restart of the installed commands without invoking a real service
manager. Production detection requires a real supported service manager and
fails closed otherwise; the seam exists only under the test process. The fake
API is the existing `FakeOpencodeServer` from `tests/supervisor/test_session_bridge.py`.

Alternative considered: shell out to `systemctl --user` in tests. Rejected — it
would require a live user session and daemon provisioning, which the plan and
the hermetic policy prohibit.

### D6. The service suite is hermetic and does not trip the fault-suite guard

`tests/supervisor/test_supervision_service.py` installs into a temporary
`HOME` with the real `scripts/install-orchestrator.sh` (the pattern from
`tests/installer/test_installers.py`), and defines its own guard that forbids
external network and real service-manager provisioning while permitting the
loopback fake API, local subprocesses, and the temporary sandbox. It does not
import or rely on the fault suite's guard, so installing into the sandbox is
allowed where the fault suite would refuse it.

## Risks / Trade-offs

- **Packaging could be mistaken for enablement.** → The installer deploys only
  a template and document; the service check reports "not enabled"; the
  activation step is the sole enable path and is probe-gated.
- **A test seam could become an unguarded production backend.** → The fake
  service manager is supplied only by the suite; production detection requires a
  real manager and `require_authority_backend` fails closed.
- **The doctor service check could regress legacy installs.** → The probe is
  read-only, reports unconfigured states as informational, and is exercised by
  a test that runs doctor with no service and no supervised job.
- **Template drift across installers.** → One shared install step; a sandbox
  test compares the installed artifacts byte-for-byte to the repository copies
  and asserts adapter and universal installs produce the same layout.
- **Cross-host service-manager variance.** → Only a systemd user unit is
  supported in this pass; anything else reports unsupported and fails closed.

## Migration

No data migration and no schema change. Existing installs keep working; a
repeated global install adds the template and provisioning document. Enabling
the service is an explicit operator action after a reinstall and a passing
activation probe. `opsx-plan doctor` gains a new informational check; legacy
unsupervised installations are unaffected.

## Open Questions

- The exact template placeholder syntax and the rendered unit filename
  (implementation detail; does not change the specs).
- Whether the fake service manager lives in the new suite or is shared with a
  future installer test; either is acceptable without changing the specs.
