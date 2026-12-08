# Proposal: add-supervision-service-packaging

## Why

The supervision stack is built, individually covered, and proven end to end:
`opsx-plan supervise serve` and `supervise watchdog` already run a real service
host that owns session lifetime, reconciles after restarts, and enforces the
operator authority boundary. But nothing packages that host as an OS-managed
service. An operator must today keep `opsx-plan supervise serve` alive in a
foreground terminal, so restart survival and unattended operation are not
actually deliverable, and there is no versioned provisioning artifact that names
the manual account, store, and activation steps.

Packaging is also the one place where a mistake turns a careful,
activation-gated system into something that runs unattended by accident. It must
therefore land last, after the ownership, authorization, budget, observability,
and fault-injection foundations are green, and it must install the service
disabled by default so that no unattended action can run before those
foundations are complete.

## What Changes

- Add a Linux systemd user unit template and a provisioning document for the
  supervision service, version-controlled in the repository and deployed by the
  existing shared orchestrator installer path (so every adapter install and the
  universal install deploy them identically).
- Deploy the service **disabled by default**: the installer SHALL NOT enable,
  start, or activate the service and SHALL NOT create or modify OS accounts.
  Enabling is a separate, documented operator step.
- Gate unattended activation on the existing mandatory activation probe: the
  service SHALL NOT be enabled on a host whose boundary cannot be verified, and
  non-Linux service managers and non-OpenCode session bridges remain
  unsupported and fail closed rather than substituting a weaker posture.
- Extend `opsx-plan doctor` with a read-only service check that reports the
  installed unit/template state, the supervisor ledger schema version, and the
  backend capability status alongside the existing installation checks, without
  provisioning anything or failing legacy unsupervised installations.
- Add `tests/supervisor/test_supervision_service.py`: an installer-sandbox suite
  that deploys the disabled service through the real installer, exercises
  start/kill/restart of the installed commands against a loopback fake API and a
  fake service manager, asserts the activation probe fails closed on an
  unsupported host, and performs no daemon provisioning.
- Document the install/activation/provisioning flow in `core/plan-supervision.md`,
  `docs/opsx-plan-operator-workflow.md`, and `orchestrator/README.md`.
- Preserve every existing adapter and unsupervised behavior; no new manifest key
  and no change to legacy commands.

## Capabilities

### New Capabilities

(None. This change packages existing `durable-plan-supervision` behavior and
introduces no new system capability.)

### Modified Capabilities

- `durable-plan-supervision`: adds the Linux service-packaging contract — the
  versioned unit template and provisioning document, disabled-by-default
  installation with no account changes, activation gated on the mandatory
  activation probe, fail-closed non-Linux/non-OpenCode behavior, and the
  clarification that packaging a disabled unit template is not the automatic
  provisioning the boundary contract forbids. It also adds the `opsx-plan
  doctor` service/schema/backend reporting requirement.
- `shared-orchestrator-installation`: adds the service unit template and
  provisioning document to what every global install deploys, keeps that
  deployment idempotent and stale-detectable, and confirms it happens disabled
  and without account changes.
- `universal-installer`: requires the universal install to package the service
  through the same shared mechanism as the adapter installs, producing an
  identical installed service layout, while leaving adapter selection and
  existing adapter installers unchanged.
- `orchestrator-module-layout`: places the service-packaging/doctor-check code in
  a concern-named, importable runtime module (or versioned data directory) that
  follows the shared runtime-module discipline and is operable without the
  authority boundary.

## Impact

- **Code:** `scripts/install-orchestrator.sh` (deploy unit template and
  provisioning doc), the adapter installers and universal `install.sh` through
  the shared path, and the installer verification helpers in
  `lib/install-common.sh`. A new concern-named runtime module under
  `lib/orchestrator/` owns the read-only service/doctor probe; `run_doctor_checks`
  in `orchestrator/opsx-plan.py` wires it in beside `_check_stale_install`.
  A new `systemd/` (or equivalent) template directory and provisioning document
  are added to the runtime tree.
- **Tests:** new `tests/supervisor/test_supervision_service.py` (the
  `tests/supervisor` package already has `__init__.py`), reusing the temporary
  `HOME` installer-sandbox pattern from `tests/installer/test_installers.py` and
  the loopback fake API from `tests/supervisor/test_session_bridge.py`; no
  external network, paid model, or daemon provisioning.
- **Docs:** `core/plan-supervision.md` gains a service-packaging/provisioning
  section; `docs/opsx-plan-operator-workflow.md` and `orchestrator/README.md`
  document install, activation, and the disabled-by-default stance.
- **Dependencies:** builds on the archived
  `add-supervision-fault-injection-tests`, `establish-operator-authority-boundary`,
  `enforce-broker-mediated-approvals`, `add-supervision-budgets`, and
  `add-supervision-observability`. Stdlib and runtime only; no new required model
  role and no external dependency.
- **Compatibility:** additive. Existing adapter installs, project installs,
  unsupervised runs, and all existing command output are unchanged; the service
  is deployed disabled and never activates itself.
