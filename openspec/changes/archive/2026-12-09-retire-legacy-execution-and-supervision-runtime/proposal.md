## Why

The deterministic stack is now unused. Changes 1–6 pinned the native contract,
removed the compiler as an authoring dependency, moved model configuration off the
runner, and rewrote every installer around an explicit retained inventory, so no
supported installer deploys `opsx-plan`, `opsx-run`, `opsx-watch-plan`, the
supervisor, the supervised agents, the controller-round distribution, or the DSH
dispatch shim any more. What remains is the code itself: `orchestrator/opsx-plan.py`,
28 `lib/orchestrator` modules, the `lib/supervisor` package, the autopilot and
watchdog entry points, the usage-emitter plugin, the three retired skills, and the
controller-round reviewer with its templates and generated copies.

Leaving the sources in place is not neutral. Every live spec that still mentions
them, every document that still teaches them, and every test that still exercises
them keeps a second execution authority in the repository, and a reader cannot
tell which one is real. Four capabilities' worth of requirements still mandate
telemetry writing, report and dashboard commands, and a supervision service that
nothing installs and no one drives.

The offline pricing catalog and the offline metrics aggregation are a different
case: they are useful, runtime-independent utilities. This change keeps them and
detaches the one function that read the supervisor ledger this change deletes.

## What Changes

- **BREAKING** for anyone still invoking the deterministic runtime: the entire
  `lib/orchestrator` package and `orchestrator/opsx-plan.py` are deleted, so there
  is no `opsx-plan` command — no `compile`, `run`, `archive-plan`, `status`,
  `doctor`, `models`, `logs`, `gates`, `use`, `reset`, `supervise`, `autopilot`,
  or `report`/`dashboard` — and no `opsx-run` single-change runner.
- **BREAKING** for anyone running a supervised service: `lib/supervisor`,
  `scripts/install-orchestrator.sh`, `scripts/opsx-watch-plan`, the autopilot
  installer entry points, `systemd/opsx-supervise.service.in`, the
  `opsx-supervise` and `opsx-worker-exec` shims, and the four supervised OpenCode
  agents are deleted. `.opsx-run/`, adapter controller state, and all historical
  plans, archives, supervisor store data, and OpenSpec history are retained and
  untouched.
- Delete `scripts/opsx-watch-plan` and the `opsx-status` OpenCode command with the
  watcher and runner they observed.
- Delete the controller-round distribution: the `core/phase-agents/reviewer.md`
  canonical body, its OpenCode, Claude Code, Codex CLI, plugin, and DSH templates
  and generated copies, the plugin `agent-templates/` directory, and the
  corresponding `_SPECS` entries in `scripts/generate-phase-agents.py`. The
  generator drops from nine canonical bodies, twenty-one templates, and
  twenty-four outputs to eight of each, and the drift check reports eight.
- Delete the usage-emitter plugin (`adapters/opencode/plugins/opsx-usage-emitter.js`
  and its `package.json`) and `tests/opencode/test-opsx-usage-emitter.js`, so
  nothing collects usage live.
- Delete the `opsx-plan-manifest`, `opsx-plan-ops`, and `opsx-supervision` skill
  sources, and the DSH `bin/opsx-dsh-worker` shim with the DSH execution role
  files.
- Delete the supervision documentation: `docs/opsx-supervision-runbook.md`,
  `docs/opsx-supervision-service.md`, `core/plan-supervision.md`,
  `orchestrator/README.md`, and `orchestrator/samples/`. Delete, rather than
  rewrite, `docs/opsx-plan-operator-workflow.md` and
  `docs/opsx-autopilot-runbook.md`: their every heading and command describes the
  retired CLI and the deleted autopilot unit.
- Delete the `systemd/` packaging with the surfaces it starts —
  `opsx-supervise.service.in`, `opsx-autopilot.service.in`, and
  `opsx-autopilot.service.d/plan.conf.in` — and delete
  `core/model-efficiency-workflow.md` with the `report`/`dashboard` workflow it
  documents.
- Retire the retired inventory's **source mappings** for the paths whose producing
  source this change deletes, and keep the installed paths in the retired
  inventory. A stale pre-change copy is then reported by path and kept — never
  deleted by name — and `--verify` reports it without failing.
- Keep `lib/pricing/` and `lib/metrics/` as independent offline utilities, remove
  `_ledger_reservation_totals` from `lib/metrics/aggregator.py`, and report the
  affected reserved-cost, reserved-elapsed, and reservation-count figures as not
  reported.
- Delete runner-only tests, goldens, and fixtures, keep only the coverage that
  still describes a live contract, and add coverage for the detached offline
  aggregation.
- Update `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, `TODO.md`, `core/`
  references, `models.example.toml`, and the repository skill references to state
  what is no longer supported and why no compile or supervisor step is needed, and
  remove every inbound link to a deleted document.
- Add no new executor, ledger, scheduler, telemetry service, or compatibility
  alias.

## Capabilities

### New Capabilities

None. This change retires and amends existing capabilities; it introduces no new
one.

### Modified Capabilities

Ten capabilities are retired outright, and thirteen are amended.

Retired:

- `durable-plan-supervision`: the ledger, watchdog, recovery, budgets, service,
  endpoints, and supervised-role requirements lose their subject with
  `lib/supervisor`.
- `orchestrator-module-layout`: source layout, entrypoint surface, test mirroring,
  and partial-install diagnosis for the deleted runtime and supervisor packages.
- `plan-operator-cli`: the whole `opsx-plan` command surface.
- `plan-watch-handoff-visibility`: the `opsx-watch-plan` banner and follow-mode
  contract.
- `implementer-model-escalation`: the escalation threshold, role, and dispatch
  swap.
- `finding-recurrence-detection`: controller finding persistence, locus
  normalization, and the recurrence ceiling.
- `plan-git-delivery`: the deterministic delivery branch and pull-request state
  machine.
- `plan-driven-claude-code-execution`: `opsx-plan`'s Claude Code worker dispatch.
- `plan-driven-opencode-execution`: `opsx-plan` / `opsx-run` OpenCode dispatch,
  compile, single-change runs, and the supervised session bridge.
- `plan-manifest-lifecycle`: the remaining manifest, archive-plan, and JSON
  execution-state requirements.

Amended:

- `plan-run-observability`: telemetry writing, the usage-emitter sidecar and its
  consumer, report, dashboard, live collection, and every supervision projection
  requirement retire; the pricing catalog and offline read-only aggregation are
  retained, with the supervisor-ledger reservation query replaced by an explicit
  "not reported".
- `phase-agent-generation`: the controller-round reviewer body, its templates, its
  generated copies, and its generator entry retire; generation renders exactly the
  eight native outputs.
- `reviewer-corrective-handoff`: the controller's durable
  `last_review.fix_prompt` / `latest_fix_prompt` persistence retires; the native
  reviewer `fix_prompt` contract is untouched.
- `adapter-model-configuration`: the `opsx-plan models` CLI, the allowlist, and the
  supervised-role requirements retire; the four native roles and generic
  readability of any other key remain.
- `shared-orchestrator-installation`: the attribution ladder is restated so a
  retired path whose source is deleted is reported and kept, and the autopilot,
  supervised-service, executable, and sample deployment stay retired.
- `universal-installer`: `--verify` semantics are stated precisely for a
  source-absent retired path.
- `plan-authoring-guidance`: the documentation SHALLs that describe `opsx-plan` /
  `opsx-run` are replaced by the native route.
- `dsh-adapter`: the twelve execution requirements retire, leaving the authoring
  install and its support requirements; the shim is reported rather than removed.
- `codex-cli-adapter`: the three execution-agent source requirements, the durable
  state file, core contract preservation, and the direct-stage-invoke guard retire,
  leaving the authoring install and plugin manifest.
- `claude-code-plan-authoring`: the `opsx-run` single-change-loop clause and the
  shared `opsx-plan` / `opsx-run` global-install scenario retire, keeping adapter
  and plugin authoring packaging and upstream routing.
- `task-completeness-gates`: the three supervised requirements — repair
  self-certification, the acceptance-verdict rule with its verifier-independence
  predicate, and the supervised completion checklist — retire; the native
  manual-marker, advancement, reviewer, archiver, and implementer requirements are
  preserved.
- `archive-commit-hygiene`: the adapter-consistency clause drops the retired
  Claude, Codex, and plugin archiver definitions and keeps the OpenCode one; the
  archive-tracking requirements are untouched.
- `plan-handoff-gate`: only the clauses naming the retired runtime and conductor
  are removed; the clean-`HEAD` record, content proof, and local-only Git rules are
  preserved.

## Impact

- Deleted source: `orchestrator/` (entrypoint, `README.md`, `samples/`), the whole
  `lib/orchestrator` package, `lib/supervisor`, `scripts/install-orchestrator.sh`,
  `scripts/opsx-watch-plan`, all of `systemd/`
  (`opsx-supervise.service.in`, `opsx-autopilot.service.in`,
  `opsx-autopilot.service.d/plan.conf.in`), `core/phase-agents/reviewer.md`,
  `core/plan-supervision.md`,
  `adapters/opencode/bin/{opsx-supervise,opsx-worker-exec}`,
  `adapters/opencode/plugins/`, `adapters/opencode/commands/opsx-status.md`, the
  four supervised OpenCode agents, the `opsx-reviewer` copies and templates, the
  Claude Code, Codex CLI, plugin, and DSH execution agent copies with their
  templates, the plugin `agent-templates/` directory, the DSH worker shim and role
  files, the three retired skills, `docs/opsx-supervision-runbook.md`,
  `docs/opsx-supervision-service.md`, `docs/opsx-plan-operator-workflow.md`,
  `docs/opsx-autopilot-runbook.md`, and `core/model-efficiency-workflow.md`
  (whose entire subject is the deleted `report`/`dashboard` workflow).
- Edited source: `lib/install-common.sh` (retired source mappings),
  `lib/metrics/aggregator.py` (drop the ledger query),
  `scripts/generate-phase-agents.py` (drop the four non-OpenCode specs and the
  reviewer role) with regenerated outputs, `models.example.toml`, the installers'
  retired-inventory callers where they name a deleted source, and the generator
  count assertions in `tests/adapters/test_generated_phase_agents.py`.
- Tests: the whole `tests/orchestrator/` and `tests/supervisor/` trees, the
  usage-emitter test, the DSH worker and DSH role-instruction tests, the
  evidence-creep test, and the runner goldens under `scratchpad/` are deleted;
  `tests/installer/test_installers.py` attribution cases are retargeted onto
  surviving sources; `tests/scripts/test_models_config.py` and
  `tests/scripts/test_plan_validator.py` drop their references to deleted
  surfaces.
- Documentation: `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, `TODO.md`, `docs/`,
  `core/README.md` and the `core/` references, `skills/opsx-controller/` references,
  `adapters/*/support/`, the adapter project-guidance snippets, and
  `.github/workflows/test.yml` (drop the JS suite step).
- Retained, not converted: `.opsx-plan/`, `.opsx-run/`, the recorded supervisor
  store paths, adapter controller state, plans, `openspec/changes/archive/`,
  OpenSpec history, `lib/pricing/`, `lib/metrics/`, `lib/models/`, the installed
  `plan_validator.py` module, and the `opsx-validate` entry point.
- Out of scope: deleting or converting historical or user data, porting to a
  non-OpenCode client, adding native telemetry or reporting, converting legacy
  state into an agent ledger, modifying upstream OpenSpec, and repairing the parked
  mixed-model leaderboard change.
