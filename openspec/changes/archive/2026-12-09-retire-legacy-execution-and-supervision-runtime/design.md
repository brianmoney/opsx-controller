# Design: retire-legacy-execution-and-supervision-runtime

## Context

Changes 1–6 are archived and the native path is self-sufficient. Change 6 already
rewrote every installer around an explicit retained inventory, so **nothing
installs the retired artifacts any more**. This change therefore deletes *source*,
not install behaviour. The only installer code it touches is the attribution
ladder, and that is the one design decision this document exists to settle.

`HEAD` at authoring time is `a95e68d`, tracked worktree clean. Dependencies
`replace-plan-compile-dependency-with-readonly-validation` and
`replace-legacy-installation-with-native-inventory` are archived at `8c99ca8` and
`a95e68d`. The operator cleared the plan's human gate on this change for this run
(`HUMAN_GATES: none`, recorded in the run ledger).

## D1. The retired-inventory decision (the decision this change owes)

### The problem

`lib/install-common.sh` carries a two-tier attribution ladder.
`opsx_file_is_attributed` first calls `opsx_retired_source <surface> <rel>`, which
resolves a retired installed path to a repository source through
`OPSX_RETIRED_SOURCE_{GLOBAL,PROJECT}` and `OPSX_RETIRED_DIRECTORY_{GLOBAL,PROJECT}`;
if the resolved file does not exist, the function falls through to
`adapters/<surface>/<suffix>` and `<suffix>` and then returns 1. Tier 1 (a fresh
render of that source, byte-compared) applies only when a source resolves. Tier 2
is the phase-agent generator's marker comment, which needs no source.

This change deletes the sources those mappings point at — `orchestrator/opsx-plan.py`,
`scripts/opsx-watch-plan`, `adapters/opencode/bin/{opsx-supervise,opsx-worker-exec}`,
`adapters/dsh/bin/opsx-dsh-worker`, `lib/orchestrator`, `lib/supervisor`, and
`orchestrator/samples`. Left alone, every one of those mappings would point at a
deleted file: tier 1 could never succeed, and the spec's tier-1 scenarios — which
demonstrate attribution with `~/.local/bin/opsx-plan` "matching a fresh render of
the repository copy" and with `~/.config/opencode/agents/opsx-supervisor.md`
re-rendered from its adapter source — would assert something impossible.

### Decision

**Option (a), applied to the source mappings, with the installed paths retained:**

1. Delete every `OPSX_RETIRED_SOURCE_*` and `OPSX_RETIRED_DIRECTORY_*` mapping
   whose repository source this change deletes. The ladder then never resolves a
   retired installed path to a file that no longer exists, and a mapping to a
   deleted file is treated as the authoring defect it is rather than tolerated.
2. Keep those installed paths in `OPSX_RETIRED_{GLOBAL,PROJECT}`, so removal and
   verification still visit and name them.
3. Keep every mapping whose source survives, so tier 1 keeps working where it can.

Per scope, ten mappings are removed and five are kept:

| Installed path | Source | Disposition |
|---|---|---|
| `.local/bin/opsx-plan` | `orchestrator/opsx-plan.py` | mapping removed (source deleted) |
| `.local/bin/opsx-run` | `orchestrator/opsx-plan.py` | mapping removed (source deleted) |
| `.local/bin/opsx-watch-plan` | `scripts/opsx-watch-plan` | mapping removed (source deleted) |
| `.local/bin/opsx-supervise` | `adapters/opencode/bin/opsx-supervise` | mapping removed (source deleted) |
| `.local/bin/opsx-worker-exec` | `adapters/opencode/bin/opsx-worker-exec` | mapping removed (source deleted) |
| `.local/bin/opsx-dsh-worker` | `adapters/dsh/bin/opsx-dsh-worker` | mapping removed (source deleted) |
| `.local/lib/opsx-controller/lib/orchestrator` | `lib/orchestrator` | mapping removed (source deleted) |
| `.local/lib/opsx-controller/lib/supervisor` | `lib/supervisor` | mapping removed (source deleted) |
| `.local/lib/opsx-controller/samples` | `orchestrator/samples` | mapping removed (source deleted) |
| `.local/lib/opsx-controller/systemd` | `systemd` | mapping removed (source deleted — see below) |
| `.local/lib/opsx-controller/plan-authoring.md` | `core/plan-authoring.md` | mapping kept, tier 1 live |
| `.local/lib/opsx-controller/lib/metrics` | `lib/metrics` | mapping kept, tier 1 live |
| `.local/lib/opsx-controller/lib/pricing` | `lib/pricing` | mapping kept, tier 1 live |
| `.local/lib/opsx-controller/lib/models` | `lib/models` | mapping kept, tier 1 live |
| `.local/lib/opsx-controller/docs` | `docs` | mapping kept, tier 1 live |

(The project scope repeats each row under `.opsx-controller/`; the count is the
same.)

### Why (a) and not (b)

Option (b) — keep the mappings and attribute by generated marker only — cannot
work for the paths that matter most. `opsx-plan`, `opsx-run`, `opsx-watch-plan`,
`opsx-supervise`, `opsx-worker-exec`, and `opsx-dsh-worker` are hand-written
files installed by copy with model substitution; none carries the generator
marker. The four supervised agents (`opsx-supervisor`, `opsx-acceptance-reviewer`,
`opsx-fixer`, `opsx-verifier`) are also marker-free, which is exactly why change 6
needed tier 1's rendered comparison for them. Option (b) would therefore claim an
attribution path that cannot attribute, which is the same defect in a new costume.

Option (a) also keeps the floor that matters: **the installer never deletes a file
it cannot attribute.** The only alternative that would actually *remove* these
stale copies is attribution by pinned content or by path name, and the live
`shared-orchestrator-installation` requirement forbids exactly that ("SHALL NOT
carry a per-path table of content checks for source-absent retired paths, and SHALL
NOT attribute a file by path alone"). A stale legacy binary is a fact about the
operator's home directory, not a thing the repository can prove it wrote.

### The resulting `--verify` behaviour (stated, not implied)

For a machine that still holds a pre-change legacy install, the outcome is
defined and non-contradictory:

- **Before a reinstall**, `--verify` exits non-zero and names the *missing*
  retained artifacts (the `plan_validator.py` module and the `opsx-validate` entry
  point, which a pre-change install never deployed). That is the correct verdict:
  the machine is not a valid native install.
- **After a reinstall**, `--verify` exits zero. The retained inventory is present;
  each stale source-absent retired copy is printed once as
  `Verify: unattributable, kept <path>` on stdout and left on disk. Nothing is
  deleted, nothing is reported as a failed removal, and no path is judged by name.
- **A stale copy the repository can still attribute** — a `plan-authoring.md` that
  matches `core/plan-authoring.md`, a `lib/metrics` file that matches, or a
  generated agent copy carrying the marker — is removed and reported, and if it is
  still present when `--verify` runs, `--verify` exits non-zero because that is the
  removal the install failed to perform.
- **An empty scope** receives none of these artifacts, which is the plan's
  "clean reinstall produces no retired OPSX artifact" success parameter.

The installer never fails the install because of an unattributable stale file, and
never widens its inventory to chase one.

### Second-order consequence: the `systemd` mapping retires with its last source

`systemd/` holds exactly three files at `HEAD`:
`opsx-supervise.service.in`, `opsx-autopilot.service.in`, and
`opsx-autopilot.service.d/plan.conf.in`. The first goes with the supervisor
(D2), and the other two go with the autopilot surface recorded below, so after
this change `systemd/` holds no tracked file and has no source. D1's own rule
therefore applies to it: the `.local/lib/opsx-controller/systemd` mapping is
removed, and the installed path stays in `OPSX_RETIRED_{GLOBAL,PROJECT}` so a
stale installed tree is still visited and named.

The consequence is stated rather than left to be discovered: a pre-change home
that holds `~/.local/lib/opsx-controller/systemd/opsx-autopilot.service.in` (or
the drop-in) now holds a tree with no current source, so
`opsx_directory_is_wholly_attributed` cannot attribute a single file in it. The
upgrade prints `Unattributed; keeping: <path>` for the directory and leaves it
byte-identical, and `--verify` reports it without failing once the retained pair
is present. That is the same outcome D1 gives every source-absent retired path,
and it means `tests/installer/test_installers.py`'s legacy-upgrade case must
expect the seeded `systemd` tree to be **kept and reported** instead of removed —
the one expectation this change has to reverse, and it does so explicitly in
tasks 3.1 and 10.1 rather than by leaving a red test behind.

### The autopilot unit is deleted, not merely unreferenced

This change deletes `systemd/opsx-autopilot.service.in` and
`systemd/opsx-autopilot.service.d/plan.conf.in` along with the `opsx-plan
autopilot` entry point they invoke. The plan's literal enumeration names the
supervisor service unit and the autopilot entry points but not these two
templates; deleting them is a small, recorded **plan-scope inference**, not a
plan amendment, and it is justified three ways:

1. **Purpose.** The change's Purpose is "Remove the deterministic plan engine …
   autopilot/watcher …", of which the unit template is a part: its
   `ExecStart=%h/.local/bin/opsx-plan autopilot` names an executable and a
   subcommand this change deletes, so as data it can only mislead.
2. **A removed requirement.** `plan-operator-cli`'s autopilot requirement is
   REMOVED by this change (`specs/plan-operator-cli/spec.md`), so no live
   requirement mandates the unit any more.
3. **Surviving prohibitions.** `shared-orchestrator-installation` and
   `universal-installer` already require that a supported installer SHALL NOT
   deploy "a supervision or autopilot service unit, template, or runbook". An
   uninstalled template is not deployed today, but keeping repository data whose
   only purpose is deployment contradicts the prohibition's intent and leaves
   `lib/install-common.sh`'s `systemd` source mapping attributing a stale
   installed copy to a source that ought not to exist.

If the operator vetoes this inference and keeps the two templates, the change
still holds together: the `systemd` mapping stays, but a stale installed
`systemd` tree is still reported and kept as a whole, because
`opsx_directory_is_wholly_attributed` fails on the deleted supervisor template it
also contains. Nothing else in the change depends on the choice.

## D2. Deletion inventory

Deleted source, grouped by the surface it belongs to:

- **Deterministic runtime.** `orchestrator/opsx-plan.py`, the whole
  `lib/orchestrator` package (`__init__`, `base`, `cmd_archive_plan`,
  `cmd_autopilot`, `cmd_autopilot_install`, `cmd_doctor`, `cmd_gates`, `cmd_logs`,
  `cmd_models`, `cmd_run_one`, `cmd_status`, `cmd_supervise`, `cmd_use`,
  `compiler`, `cost`, `dashboard`, `delivery`, `doctor`, `evidence_creep`,
  `groundtruth`, `journal_dispatch`, `logs`, `planref`, `report`, `state`,
  `supervision`, `supervision_service`, `telemetry`), `scripts/install-orchestrator.sh`,
  `scripts/opsx-watch-plan`, and the autopilot installer entry points.
- **Supervision and its packaging.** `lib/supervisor` in full,
  `systemd/opsx-supervise.service.in`, `systemd/opsx-autopilot.service.in`,
  `systemd/opsx-autopilot.service.d/plan.conf.in` (leaving `systemd/` with no
  tracked file; see D1), `adapters/opencode/bin/opsx-supervise`,
  `adapters/opencode/bin/opsx-worker-exec`, and the four supervised OpenCode
  agents.
- **Controller-round distribution.** `core/phase-agents/reviewer.md`, the
  `opsx-reviewer` templates and generated copies in every distribution, the
  Claude Code, Codex CLI, plugin, and DSH implementer/reviewer/archiver copies with
  their templates, `plugins/opsx-controller/agent-templates/`, the matching
  `_SPECS` entries, and the DSH `bin/opsx-dsh-worker` shim with its role files.
- **Observation surfaces.** `adapters/opencode/commands/opsx-status.md`, the
  usage-emitter plugin and its `package.json`, and
  `tests/opencode/test-opsx-usage-emitter.js`.
- **Skills.** `skills/opsx-plan-manifest`, `skills/opsx-plan-ops`,
  `skills/opsx-supervision`.
- **Documentation.** `docs/opsx-supervision-runbook.md`,
  `docs/opsx-supervision-service.md`, `docs/opsx-plan-operator-workflow.md`,
  `docs/opsx-autopilot-runbook.md`, `core/plan-supervision.md`,
  `orchestrator/README.md`, `orchestrator/samples/`, and
  `core/model-efficiency-workflow.md` (whose entire subject is the deleted
  `report`/`dashboard` workflow; its mandate is the `plan-run-observability`
  requirement this change retires, and the surviving installer specifications
  already forbid deploying a supervision or autopilot runbook).

Retained deliberately: `lib/pricing/`, `lib/metrics/`, `lib/models/`,
`lib/install-common.sh`, `scripts/models_config.py`, `scripts/opsx-models`,
`scripts/plan_validator.py`, `scripts/opsx-validate`, `scripts/generate-phase-agents.py`,
`core/phase-agents/{orchestrator,change-writer,review,integration-auditor,repo-hygiene,split-materializer,implementer,archiver}.md`,
`adapters/opencode/agents/opsx-{implementer,archiver}.md` and their templates,
`adapters/claude-code/agents/opsx-plan-author.md`, the `opsx-plan` authoring skill
and `/opsx-plan` command, the support READMEs and `plan-authoring.md` references.

The two operator documents are deleted rather than rewritten: `docs/opsx-plan-operator-workflow.md`
(2,054 lines: activation, `doctor`, budgets, gates, logs, notifications,
branch/PR delivery) and `docs/opsx-autopilot-runbook.md` (295 lines) describe
only the retired CLI and its deleted systemd unit, in every heading and every
command. A runbook for a command that no longer exists is worse than no runbook,
and there is nothing left to correct: their surviving inbound links are removed
by task 12.1.

### Plan-scope inferences

Four deletions go beyond the plan's literal path enumeration. Each is a
consequence of the plan's own Purpose and of requirements this change removes,
and each is recorded here so the operator can veto it by name rather than
discover it in a diff:

- `core/model-efficiency-workflow.md` — its entire subject is the
  `report`/`dashboard` workflow that retires with `plan-run-observability`.
- `systemd/opsx-autopilot.service.in` and
  `systemd/opsx-autopilot.service.d/plan.conf.in` — the unit invokes
  `opsx-plan autopilot`, a deleted executable and subcommand, and the surviving
  installer specifications already forbid deploying it.
- `docs/opsx-plan-operator-workflow.md` — a 2,054-line operator loop for the
  deleted CLI; deleted, not rewritten.
- `docs/opsx-autopilot-runbook.md` — a 295-line runbook for the deleted
  autopilot command and its deleted unit; deleted, not rewritten.

Nothing installs any of the retained set differently than it did before this
change; change 6 already settled installation.

## D3. Generator counts after the change

`scripts/generate-phase-agents.py` declares one spec after this change: the
OpenCode distribution, rendering the native role tuple
`(implementer, archiver) + (orchestrator, change-writer, review,
integration-auditor, repo-hygiene, split-materializer)` = **8 roles**. The five
non-OpenCode specs — Claude Code, Codex CLI, the Codex plugin copy, DSH, and the
OpenCode controller plugin — are deleted with their templates.

- canonical bodies used: **8** (all eight `core/phase-agents/*.md` files)
- templates: **8** (`adapters/opencode/agent-templates/opsx-<role>.md.tmpl`)
- committed outputs: **8** (`adapters/opencode/agents/opsx-<role>.md`)

The header comment's arithmetic becomes `1 x 8`. `--check` prints
`ok: 8 generated file(s) up to date`. `tests/adapters/test_generated_phase_agents.py`
must derive its counts from the generator's own rendered key set rather than
asserting the old literals `24` and `21`; its role table keeps only the eight live
roles, and its "missing canonical body" and "empty canonical body" cases move off
`core/phase-agents/reviewer.md` onto a role that survives (`archiver`).

The `opsx-implementer` and `opsx-archiver` bodies survive because the OpenCode
orchestrator still dispatches those two agents; only the *controller-round
distributions* of them are deleted.

## D4. Retained offline utilities and the detached ledger path

`lib/pricing/` (catalog, loader, resolver) is untouched. `lib/metrics/` keeps
every aggregation function, and loses exactly one thing:
`_ledger_reservation_totals`, which imported `lib.supervisor.ledger` to read
job-level reserved totals. `collect_core_metrics` no longer calls it.

The reserved-cost, reserved-elapsed, and reservation-count figures are reported
**as not reported**, not as `0`, so a reader cannot mistake an absent component
for a measured one. `lib/orchestrator/cost.py` is deleted with its package; the
catalog and loader it wrapped already live in `lib/pricing/`, so no capability is
lost. The supervisor-family leaderboard filter stays: it is a pure function over
stored records and remains correct (and vacuous) with no supervisor records left
to filter.

Tests must cover the detached path: import `lib.metrics.aggregator` in an
environment with no `lib.supervisor` package and aggregate stored records,
asserting the reserved figures are not reported and that a pre-existing supervisor
store is untouched.

## D5. Acceptance surface

Proportional to a `phase` change that deletes code: the surface is *absence, and
what absence does to a live machine*, not a new feature's error paths.

**Runtime-absence classes.** Each retired executable, package, shim, agent, skill,
plugin, command, and document is absent from source; absent from a fresh install
at global and project scope; not referenced by any live spec requirement; not
referenced by any live document, command, or supported agent instruction; and has
no import, no entry point, and no compatibility alias anywhere in the repository.
A stale copy at a previously installed path is reported and kept (D1), never
deleted by name.

**Registry and scope cases.** Global and project scope each have a retained
inventory (present ⇒ `--verify` ok) and a retired inventory split into
*source-surviving* (tier 1 live), *marker-bearing* (tier 2 live), and
*source-absent* (reported, kept). The dsh adapter has no validator pair; the four
shared-payload adapters and the universal installer have one. The generator has one
distribution, eight roles, and a drift check.

**Cache invariants.** Not applicable: this change adds no cache, no memoization,
and no keyed store. The offline aggregation remains read-only and idempotent
(covered by the retained aggregator requirements).

**Parity checks.** Generated output equals a fresh render of its template for all
eight roles; the four shared-payload installers and the universal installer deploy
an identical validator pair; the installed OpenCode agent set equals the eight
generated names; `core/phase-agents/` holds exactly the eight bodies the generator
renders; the Docker-free test suites and `openspec validate --all --strict` agree
that no live spec mandates a retired executable.

**Guards.** No credential or secret handling changes; this change deletes the
supervised authority boundary, so its guards retire with their subject rather than
being weakened. The inherited content-blind exact-path cleanup stays exactly as the
archived changes left it (see D7) — it is not tightened, loosened, or extended. No
push, remote branch, pull request, or merge is introduced. Human gates, tiers,
review convergence, split authority, and local-only Git rules are unchanged.

**Error taxonomy.** Three outcomes for a retired path, and no fourth: *attributed
and removed*, *present and reported without failing*, *absent*. The install has no
new failure mode; the only new statement is that a source-absent copy is reported
rather than matched.

**Verification timing.** In this repository a change's spec deltas reach
`openspec/specs/` only in the archive commit — the corpus history is a sequence of
`archive(...)` commits and this change's worktree carries zero `openspec/specs/`
mutation — so every "the retired vocabulary is gone from live specs" grep is a
*post-archive* property. The pre-archive evidence is delta-scoped instead: no
retired token in an `ADDED` or `MODIFIED` requirement body, and every live
requirement that carries one named by the same capability's delta under `REMOVED`
or under `MODIFIED` with a token-free body. Task 13.1 runs both halves and labels
which one the orchestrator's handoff verification repeats after archive.

## D6. Test dispositions

Per-file decisions the dispatch asked for:

- **`tests/supervisor/test_agent_contracts.py` — re-home two assertions, then
  delete.** Change 6 already removed its `InstalledAgentSurfaceTests`. What
  remains imports `lib.orchestrator.state` and `lib.orchestrator.journal_dispatch`
  throughout, drives `lib.supervisor.worker_exec` and
  `lib.supervisor.agent_contracts`, greps `lib/supervisor/worker_exec.py` in its
  allowlisted-surface case, and covers repair consumption and verifier
  independence for the deleted acceptance route. After both packages are deleted
  no test in the file describes a live contract — with one exception that must be
  moved rather than lost: `InstalledWorkerExecSurfaceTests` (line 1679, two
  cases) imports nothing from `lib.orchestrator` or `lib.supervisor` and
  exercises only the surviving `adapters/opencode/install.sh`, asserting that
  `~/.local/bin/opsx-worker-exec` and the `opsx-fixer`, `opsx-verifier`, and
  `opsx-acceptance-reviewer` agents are **not** installed. That is real
  retirement-parity coverage — no other surviving test asserts it — so it is
  re-homed into `tests/installer/test_installers.py` (alongside the existing
  `AdapterInstallerTests` absence assertions) **before** the module is deleted.
  The file's module-level imports of `lib.supervisor` mean the class cannot
  survive in place once the package is gone, which is exactly why the move must
  come first.
- **`tests/supervisor/test_supervision_service.py` — delete.** It holds
  `_ORCH_INSTALLER = scripts/install-orchestrator.sh` and imports
  `lib.orchestrator.supervision_service` in 36 places; the service it tests is the
  one this change deletes, including its installer-driven packaging classes.
- **`tests/adapters/test_opsx_dsh_worker.py` — delete.** It loads the shim module
  from `adapters/dsh/bin/opsx-dsh-worker`; the shim is deleted.
- **`tests/adapters/test_dsh_role_instructions.py` — delete.** It reads the three
  `adapters/dsh/agents/opsx-*.md` files this change deletes. Keeping it would pin
  the content of files that no longer exist. The live DSH contract — authoring-only
  installation — is covered by `tests/installer/test_installers.py`.

Apart from the one exception named above — the `InstalledWorkerExecSurfaceTests`
absence assertions, which survive only by moving to
`tests/installer/test_installers.py` — this contradicts the dispatch's
expectation that those two supervisor modules have surviving source-contract
tests: the examination above found none once `lib/supervisor` and
`lib/orchestrator` are gone, and the per-file reasoning is recorded here rather
than assumed.

The rest:

- **Delete** the whole `tests/orchestrator/` tree with `golden/` (27 modules and 6
  goldens; every module under test is deleted), the whole `tests/supervisor/` tree
  (19 modules, after the two `InstalledWorkerExecSurfaceTests` assertions are
  re-homed into `tests/installer/test_installers.py`), `tests/opencode/test-opsx-usage-emitter.js`,
  `tests/adapters/test_evidence_creep.py` (imports
  `lib.orchestrator.evidence_creep`), and the runner goldens under `scratchpad/`.
- **Keep** `tests/adapters/test_{run_mode_contract,autonomous_plan_continuation,plan_orchestrator_contract,plan_handoff_gate,adaptive_plan_splitting,plan_convergence_controls,native_agent_inventory,phase_completion_instructions,retired_ship_surfaces}.py`
  with their fixtures, `tests/test_archive_tracking_policy.py`,
  `tests/lib/**`, `tests/scripts/test_plan_validator.py`, and
  `tests/installer/test_installers.py`.
- **Rewrite** `tests/installer/test_installers.py`: its tier-1 cases copy
  `orchestrator/opsx-plan.py` to `~/.local/bin/opsx-plan` and render
  `adapters/opencode/agents/opsx-supervisor.md`, both deleted. Retarget tier 1 to
  `core/plan-authoring.md` → `~/.local/lib/opsx-controller/plan-authoring.md`,
  keep the tier-2 marker case, add the new source-absent case (a junk
  `~/.local/bin/opsx-plan` survives, is reported, and `--verify` exits zero),
  receive the re-homed `opsx-worker-exec` / supervised-agent absence assertions,
  and reverse the legacy-upgrade expectation that the seeded
  `.local/lib/opsx-controller/systemd` tree is removed: with every `systemd`
  source deleted it is now reported and kept (D1).
- **Narrow** `tests/scripts/test_models_config.py` to drop the cases that invoke
  the deleted `opsx-plan models` surface, keeping the resolver and entry-point
  coverage. **Update** `tests/scripts/test_plan_validator.py`'s live-surface
  inventories to the post-change tree.
- **Regenerate** the count assertions in
  `tests/adapters/test_generated_phase_agents.py` (D3).

## D7. Carry-forward: archived-change defects this change declines to fix

Recorded, not repaired. Neither is a task, requirement, or accepted deferral of
this change.

1. **Inherited content-blind exact-path cleanup.** Origin
   `retire-opsx-ship-conductor` (archived at `1206d20`) and
   `remove-legacy-command-surfaces`. Locus: the `rm -f` / `rm -rf` lines every
   installer carries for the ship agent, command, and skill, the `opsx-drive`
   command and skill, the five superseded commands, and the nested
   `opsx-controller.md`. Observed: those paths are removed unconditionally, with no
   attribution, so a user file at exactly one of them is destroyed. Required: such
   a file is reported and preserved. Impact: the "never delete a file the installer
   cannot attribute" floor is met by inherited precedent in that one place.
   Closing it means amending the archived changes' pinned tests, which is reopening
   archived work. `blocks_later_change: no`; disposition `carry-forward`. This
   change copies the lines verbatim into the restated attribution requirement and
   adds no line naming `opsx-ship`.
2. **`lib/models` `__pycache__` attribution.** Origin
   `replace-legacy-installation-with-native-inventory` (archived at `a95e68d`),
   locus `lib/install-common.sh::opsx_file_is_attributed`. Observed: gitignored
   `__pycache__` bytecode embeds a source path and mtime, so tier 1 cannot match it;
   `--verify` reports `lib/models` as unattributable and exits 0, and the stale
   installed directory is never removed. Required: the directory is removable on
   upgrade. Impact: no contract fails, but the `lib/models` source map never takes
   effect. Closing it needs a content-keyed special case the spec forbids.
   `blocks_later_change: no`; disposition `carry-forward`.

Note that this change makes the same shape *visible* for `lib/metrics`: after
`aggregator.py` is edited, an installed copy differs from the current source and
carries no marker, so `lib/metrics` will be reported and kept on an upgrade too.
That is the D1 rule working as stated, not a new defect, and it is not a reason to
add a third tier.

## D8. `archive-commit-hygiene` reconciliation

`archive-commit-hygiene` was last amended by `track-openspec-archive-history`
(archived at `13ae386`), which made `openspec/changes/archive/` tracked and added
the requirements that require the dated archive destination to be committed and the
retained archive tree to be readable from a fresh clone. This change touches only
the adapter-consistency requirement and changes only its definition list:

- the covered definitions become the OpenCode archiver body, its template, and its
  canonical body;
- the Claude Code, Codex CLI, plugin, and DSH archiver definitions are named as
  retired, with their deleted paths, and no requirement is left asking for parity
  with a definition that is not installed.

The change-directory-in-archive-scope, pre-commit staged-set, implementation-scope,
archive-only, dated-destination, archive-commit-as-evidence, tracked-tree, and
change-directory-deletion requirements are copied through untouched at archive
time because the delta names only the one requirement.

## D9. Documentation truth

The repository must not teach a retired surface. Updated: `AGENTS.md` (the Project
section's "deterministic compiled dispatch" model, the controller-round sub-agent
guidance, and the deploy note), `README.md`, `CONTRIBUTING.md`, `TODO.md`,
`docs/adapters.md`, `docs/claude-code-parity.md`,
`core/README.md` and the `core/*.md` references, `skills/opsx-controller/` and its
`references/*` copies, `adapters/*/support/`, the adapter project-guidance
snippets, `models.example.toml` (every `opsx-plan` example, including `models init`,
`models show`, `compile`, `run`, the `doctor` examples, and the
`controller_variant` note), `.github/workflows/test.yml` (drop the JS suite step),
and `.serena/memories/`.

Deleted, not updated: `docs/opsx-plan-operator-workflow.md` and
`docs/opsx-autopilot-runbook.md` (D2, plan-scope inference). Every heading and
command in both describes the retired CLI and its deleted unit, so there is no
surviving section to correct. Their inbound links are removed by the same task:

- `README.md:378` — the Documentation table's Operator Workflow row, plus
  `README.md:123`'s Model Efficiency Workflow link (deleted document) and
  `README.md:382`'s row for it;
- `TODO.md:124` — the ntfy approval-channel bullet naming both operator documents
  (and the sibling bullets naming deleted `lib/orchestrator` modules);
- `skills/opsx-controller/references/adapters.md:41` and
  `adapters/codex-cli/plugin/skills/opsx-controller/references/adapters.md:41` —
  the "See `docs/opsx-plan-operator-workflow.md` for the full usage-source
  precedence chain" sentence, together with the retired `dsh` dispatch row that
  precedes it.

Each surviving document states, in one place, that the deterministic runtime and
the supervisor are retired, why no compile step and no supervisor step is needed,
and that the model level `opsx-orchestrator` is the single execution authority —
the plan's Phase 3 closing intent, expressed where an operator and an agent will
read it.

## D10. Order of work

Risk order, so each step is verifiable before the next depends on it: (1) the
installer decision, because it is the only behavioural change and it must be proved
against a seeded legacy home before sources vanish; (2) the deterministic runtime
and supervisor deletion, which removes the imports everything else references;
(3) the distribution and generator deletion, which is mechanical once the bodies
are gone; (4) the observation surfaces, skills, and shim; (5) the retained-utility
detachment; (6) tests; (7) documentation; (8) gates.

## D11. What this change deliberately does not add

### Plan-handoff-gate pinned-test amendment

The `opsx-ship` occurrence count in `openspec/specs/plan-handoff-gate/spec.md`
moves from 3 to 2 because this change's delta removes the scenario clause
“routes no work to `/opsx-ship` or `/opsx-plan`”. The pinned guard in
`tests/adapters/test_retired_ship_surfaces.py` is superseded accordingly. This
decision is authorized by the frozen test docstring's delegation (“change 7's to
narrow”); this is change 7.

No executor, ledger, scheduler, telemetry service, projection, reporting command,
or compatibility alias. No state is converted or migrated. No new adapter, no new
spec capability, no changed acceptance tier, gate, split authority, or delivery
rule. The plan's remaining reconciliation work — documentation and end-to-end proof
— belongs to the next change.
