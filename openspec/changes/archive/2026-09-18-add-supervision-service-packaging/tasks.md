# Tasks: add-supervision-service-packaging

## 1. Versioned service packaging artifacts

- [x] 1.1 Add a versioned systemd user unit template for the supervision
  service host (for example `systemd/opsx-supervise.service.in`) that renders to
  run the installed `opsx-plan supervise serve` under the configured service
  identity, is disabled by default, and performs no account or store
  provisioning on install
- [x] 1.2 Add a provisioning document (for example
  `docs/opsx-supervision-service.md`) naming each manual operator step — create
  the service and worker accounts, provision the authority store, render the
  template, run the activation probe, then enable the service — and stating the
  fail-closed unsupported-host behavior
- [x] 1.3 Confirm the template and document are version-controlled data with no
  executable side effects and no reference to non-Linux service managers or
  non-OpenCode bridges

## 2. Installer deployment through the shared path

- [x] 2.1 Extend `scripts/install-orchestrator.sh` to install the unit template
  and the provisioning document into the installed runtime tree in both global
  and project modes, following the existing `install -m 0644` data-install
  pattern and replacing them on a repeated install
- [x] 2.2 Verify the adapter installers and the universal installer inherit the
  deployment solely by delegation to the shared script, with no adapter-specific
  service logic, so the installed service layout is identical for every installer
- [x] 2.3 Extend the installer verification helpers (`lib/install-common.sh`
  and each installer's `--verify`) to check the deployed template and
  provisioning document, reporting a missing artifact as a verification failure
- [x] 2.4 Ensure the installer step never enables, starts, or activates the
  service and never creates or modifies an operating-system account or the
  authority store

## 3. Read-only service probe and doctor integration

- [x] 3.1 Add a concern-named importable runtime module
  (`lib/orchestrator/supervision_service.py`) that reports the installed
  template/document paths, any installed service unit, the supervisor ledger
  schema version when a ledger is present, and the backend capability status;
  it SHALL import without side effects, use only the standard library and the
  existing runtime packages, and never write or provision
- [x] 3.2 Wire the probe into `run_doctor_checks` and its warning variant beside
  the existing stale-install checks, reporting an unconfigured or unsupported
  service state as informational rather than failing, and without failing a
  legacy unsupervised installation
- [x] 3.3 Implement the documented activation gate as a thin path over the
  existing `require_authority_backend`/`run_activation_probe`, producing the
  named unsupported-host error and offering no weaker path for a non-Linux,
  non-systemd-user, or non-OpenCode host

## 4. Hermetic service test suite

- [x] 4.1 Add `tests/supervisor/test_supervision_service.py` (the package
  already has `__init__.py`) with its own fail-closed guard that permits only
  loopback network, local subprocesses, and a temporary installer sandbox, and
  refuses external network, paid-model calls, and real daemon provisioning
- [x] 4.2 Install through the real `scripts/install-orchestrator.sh` into a
  temporary `HOME` and assert the template and provisioning document are
  deployed, the service is not enabled or started, no account or store is
  created, and the installed artifacts match the repository copies byte-for-byte
- [x] 4.3 Add a fake service-manager seam and reuse the loopback fake OpenCode
  API, then start, kill, and restart the real installed commands and assert real
  continuation or a correct human wait from durable state, with no daemon
  provisioning
- [x] 4.4 Assert the activation probe is mandatory and fails closed with a
  named error on an unsupported host, that adapter and universal installs
  produce the same service layout, and that `opsx-plan doctor` reports the
  service, schema, and backend state while staying green without supervision
  enablement

## 5. Documentation

- [x] 5.1 Add a service-packaging and provisioning section to
  `core/plan-supervision.md` covering disabled-by-default installation, the
  manual activation step, the mandatory probe, the fail-closed unsupported-host
  behavior, and the doctor service/schema/backend report
- [x] 5.2 Document the install, activation, and provisioning flow in
  `docs/opsx-plan-operator-workflow.md`, including that enabling is a separate
  deliberate operator action
- [x] 5.3 Document the installed service artifact layout and the new doctor
  check in `orchestrator/README.md`

## 6. Validation

- [x] 6.1 Run `python3 -m unittest discover -t . -s tests` and
  `node tests/opencode/test-opsx-usage-emitter.js` from the repository root and
  fix failures
- [x] 6.2 Run `openspec validate add-supervision-service-packaging --strict`
  and fix failures
