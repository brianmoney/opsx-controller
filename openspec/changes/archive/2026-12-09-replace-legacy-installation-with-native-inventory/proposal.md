## Why

Every adapter installer still deploys the deterministic runtime the agent-first
plan retires: `opsx-plan`, `opsx-run`, and `opsx-watch-plan`, the `metrics`,
`pricing`, `models`, `orchestrator`, and `supervisor` packages, the canonical
sample plan pair, the supervision and autopilot service packaging, the
`opsx-supervise` and `opsx-worker-exec` shims, the four supervised OpenCode
agents, the controller-round `opsx-reviewer`, the `/opsx-status` command, the
`opsx-plan-manifest`, `opsx-plan-ops`, and `opsx-supervision` skills, the
Claude, Codex, and dsh controller-round execution agent copies, and the
usage-emitter plugin. Nothing in the native architecture consumes any of it, and
the OpenCode `opsx-orchestrator` is now the only execution authority. An
installer that still ships the retired stack keeps that stack alive on every
machine it touches, and no mode reports the mismatch: an operator who installs
today gets a surface the repository no longer supports and cannot tell what a
correct install even looks like.

This change is also the first one that may install the read-only validator. The
validator entry point and module exist (`scripts/plan_validator.py`,
`scripts/opsx-validate`) but no installer deploys them, so plan authoring and
authorized split revalidation in an installed environment with no source
checkout have nothing to run. Installing them is what makes "one execution
authority, no deterministic tooling" operable rather than merely declared.

## What Changes

- **BREAKING** for operators of the deterministic runtime: a fresh or upgraded
  install no longer deploys `opsx-plan`, `opsx-run`, `opsx-watch-plan`, the
  runtime packages, the sample pair, the supervision or autopilot packaging,
  `opsx-supervise`, `opsx-worker-exec`, the dsh worker shim, the four supervised
  agents, the controller-round `opsx-reviewer` OpenCode agent, `/opsx-status`,
  the `opsx-plan-manifest`, `opsx-plan-ops`, and `opsx-supervision` skills, the
  Claude, Codex, dsh, and plugin controller-round execution agent copies, or the
  usage-emitter plugin.
- Rewrite the four adapter installers and the root installer around one explicit
  retained inventory named in the installer code: eight OpenCode native agents,
  the `opsx-controller` and authoring `opsx-plan` skills, the `/opsx-plan`
  authoring command, the validator pair, model configuration, and the support
  README plus `plan-authoring.md` reference per client.
- Install the validator payload at both scopes: `plan_validator.py` as
  `~/.local/lib/opsx-controller/plan_validator.py` (project
  `.opsx-controller/lib/plan_validator.py`) and `opsx-validate` as an executable
  `~/.local/bin/opsx-validate` (project `.opsx-controller/bin/opsx-validate`).
  Both placements already satisfy the three lookup layouts `scripts/opsx-validate`
  documents, so the copy is sufficient with no code change.
- Add a preview mode (`--dry-run`) that prints what would be installed and
  removed and writes nothing, and a verification mode (`--verify`) that is
  verify-only: it asserts the retained inventory is present and the retired
  inventory is absent at global and project scope, and exits non-zero when either
  assertion fails.
- Remove obsolete OPSX-owned installed copies by attribution only, on a two-tier
  ladder: re-render the still-shipped repository source with the current model
  environment and compare the result with the installed bytes, or match the
  phase-agent generator's marker line. The first tier compares a *rendered* file,
  which is what makes it work for the four supervised agents and the
  controller-round `opsx-reviewer` — all installed after placeholder substitution
  and carrying no marker. A file that matches neither tier is reported by path and
  left on disk. `--verify` fails on a retired copy that is present and
  attributable and reports an unattributable one without failing. The installer
  reports only the paths it visits in its inventory; it does not scan a directory
  for near-miss names.
- Keep, and record as an explicit inherited exception, the unconditional legacy
  exact-path cleanup that `retire-opsx-ship-conductor` and
  `remove-legacy-command-surfaces` already ship for the ship agent, command, and
  skill, the five superseded commands, the `opsx-drive` command and skill, and the
  nested `opsx-controller.md`. Their sources are gone, so no re-render can
  attribute them, and the archived changes own that behavior and the tests that
  pin it. This change neither tightens nor loosens those lines and adds no new
  content check around them.
- Keep `adapters/dsh` authoring-only: it installs the support README and the
  `plan-authoring.md` reference at global and project scope, and nothing
  executable — no worker shim, no role file, and neither the `plan_validator.py`
  module nor the `opsx-validate` entry point.
- Retire the `opsx-supervision` entry from the OpenCode orchestrator's `skill`
  allow-list in its agent template, so the installed orchestrator grants no
  retired skill and gains no new one, then regenerate the generated agents.
- Rewrite the installer test suite around the retained inventory, delete the
  suites that assert the retired surface, and keep model-configuration wiring
  coverage by asserting a retained agent that carries the reviewer role tokens.
- Update the installed project guidance snippets and state READMEs so they no
  longer describe installation facts this change makes false.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `shared-orchestrator-installation`: the shared payload becomes the validator
  pair only; the runtime, sample, supervision, autopilot, and doctor-staleness
  requirements lose their subject; removal-by-attribution is stated.
- `universal-installer`: the adapter set is unchanged, the shared payload is the
  validator pair instead of the self-contained runtime, and the preview and
  verification modes are stated for both scopes.
- `codex-cli-adapter`: the installed skill set is authoring-only, no execution
  agent is installed or bundled, and the plugin bundle keeps its authoring
  surfaces.
- `dsh-adapter`: the installer installs authoring guidance only, at both scopes,
  and nothing executable — no worker shim, no role file, no validator pair.
- `phase-agent-generation`: the installed generated-agent inventory is stated —
  the eight native agents are what an install deploys, and no controller-round or
  plugin execution copy is installed.

## Impact

- `lib/install-common.sh` and `install.sh` plus the four
  `adapters/*/install.sh` scripts; `scripts/install-orchestrator.sh` becomes
  unreferenced by every adapter (its source deletion belongs to the retirement
  change).
- `adapters/opencode/agent-templates/opsx-orchestrator.md.tmpl` and the
  regenerated agent outputs; `adapters/codex-cli/plugin/` bundle regeneration.
- Installed project guidance snippets and state READMEs under `adapters/*/`.
- `tests/installer/test_installers.py`, the retired-surface suites it contains,
  `tests/supervisor/test_agent_contracts.py`, `tests/supervisor/test_supervision_service.py`,
  and `tests/adapters/test_plan_orchestrator_contract.py`.
- No source deletion of the retired runtime, the retired skills, the dsh shim,
  the controller-round reviewer body, or their templates and generator entries:
  the retirement change owns all of it. Beyond the inherited legacy paths
  recorded below, no user configuration, history, plan, telemetry, or non-OPSX
  file is removed, and no adapter is added.
- Carry-forward recorded, not fixed: the inherited exact-path `rm -f` / `rm -rf`
  lines that `retire-opsx-ship-conductor` (at `1206d20`) and
  `remove-legacy-command-surfaces` shipped for the ship, `opsx-drive`,
  superseded-command, and nested `opsx-controller` assets stay content-blind and
  unchanged, so a user file placed exactly at one of those paths is still
  deleted; closing that is a follow-up that requires amending the archived
  changes' pinned tests (see `design.md`, "The recorded legacy-exact-path
  exception", and task 16.1).
