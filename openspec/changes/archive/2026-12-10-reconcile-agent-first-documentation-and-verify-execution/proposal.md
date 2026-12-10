# Proposal: reconcile-agent-first-documentation-and-verify-execution

## Why

This change implements **phase 8 change 8** of the approved
`openspec/plans/agent-first-architecture-overhaul-plan.md`, the node the plan
describes as making "operator documentation truthful and prove[r] the
agent-first architecture end to end". It depends on
`retire-legacy-execution-and-supervision-runtime`, which archived at `f9424a9`.

The retirement deleted the deterministic stack, but the surviving operator
surface is not yet truthful or complete:

- **Model configuration is undocumented outside the source.** The precedence
  ladder, the two configuration-file locations, the first-run seeding rule, and
  the fail-closed exit codes exist in `lib/models/resolver.py`,
  `scripts/models_config.py`, and `models.example.toml`, but no operator document
  states them. `models.example.toml` points at `core/model-efficiency-workflow.md`
  for the "full operator workflow" — a document the retirement deleted — and it
  omits the repository-local file's real path (`<repo>/.opsx-plan/models.toml`).
- **The installer's cleanup behaviour is undocumented, and the gap is
  operator-visible.** The shared helper attributes a retired artifact through two
  tiers (a re-rendered source comparison and a generated-marker grep) and keeps
  anything it cannot attribute. Because the retirement also dropped the source
  mappings whose producing source it deleted, a pre-retirement copy of
  `opsx-plan` and its siblings now has no source to be attributed against: the
  installer reports it as `unattributable, kept` and `--verify` still exits zero.
  An operator upgrading an old install therefore keeps a dead `opsx-plan` in
  `~/.local/bin` and no gate flags it. The retirement change deliberately left
  this operator-facing cleanup note to this change; it does not exist yet.
- **The inherited exact-path exception is undocumented and it deletes user
  data.** Independent of attribution, the OpenCode, Claude Code, and Codex CLI
  installers unconditionally delete a fixed set of legacy paths under
  `commands/`, `agents/`, and `skills/` — including `opsx-ship`, `opsx-drive`,
  the superseded `opsx-*` commands, and a colliding `opsx-controller` agent. A
  user file at one of those paths is removed without any content check. Nothing
  in the operator documentation says so.
- **The adapter boundary is vague.** `docs/adapters.md` says "other retained
  adapter/plugin surfaces support authoring and configuration"; it does not state
  that Claude Code and Codex CLI are authoring-only, or that DSH has no validator
  and no executable at all.
- **Worker-level token/cost attribution is unstated.** The ledger-reservation
  query was removed with the supervisor, so the reserved-cost, reserved-elapsed,
  and reservation-count figures are `not reported`. No operator document says so,
  and a reader can still expect a measured figure.
- **Nothing proves the agent-first path end to end from operator commands.**
  The plan's own run is self-run evidence; it is not a substitute for a fresh
  install driven by an operator from a disposable repository, because the
  conductor cannot spawn itself, clear its own human gate, or approve a split.

## What Changes

- Reconcile `README.md`, `AGENTS.md`, `docs/adapters.md`,
  `models.example.toml`, and the `skills/opsx-controller` package so every one of
  them names the OpenCode `opsx-orchestrator` as the single execution authority
  and agrees on the two native modes, the model-configuration ladder, the
  installer's authorization and cleanup behaviour, the preserved history, the
  unsupported adapters, and the unavailable attribution.
- Document the two native modes: a named Markdown plan conducted change by
  change, and an already-authored standalone change selected with
  `START_CHANGE: <slug>` (or `CHANGE` with no `PLAN`), with the fail-closed
  inputs the orchestrator already enforces.
- Document model configuration: `models.toml` resolved through
  `scripts/opsx-models`, the ladder `[adapters.<adapter>]` repository →
  `[adapters.<adapter>]` user → `[defaults]` repository → `[defaults]` user →
  ambient `OPSX_<ROLE>_MODEL` / `OPSX_<ROLE>_VARIANT`, a first run with no file
  seeding only the four base roles from the environment, a seeded file thereafter
  authoritative, and the exit-1 versus exit-2 distinction.
- Document the installer: the retained inventory; the two attribution tiers; the
  recorded inherited exact-path exception that deletes a colliding user file at
  the ship / `opsx-drive` / superseded-command / nested-`opsx-controller` paths
  with no content attribution; the consequence that a source-absent legacy
  artifact is reported and kept while `--verify` exits zero; and the manual
  cleanup step for a dead `opsx-plan` that no gate reports.
- Remove or explicitly historicalise stale contracts in the live documentation
  corpus, and repair the dead `core/model-efficiency-workflow.md` reference.
- Verify that the active specification corpus carries no retired requirement:
  scan it, classify every match, record the classification, and treat any
  residual stale prose as a carry-forward item (this change carries no spec
  delta, so it cannot repair requirement text).
- Write runnable, operator-executable acceptance procedures for the plan's
  controlled acceptance: a standalone session driven to archive; a multi-change
  plan session covering dependency order, a human-gate stop and resume, an
  independent review closing with named closure evidence, an accepted-content
  commit, and a clean-`HEAD` handoff; split materialization with no deterministic
  tooling on `PATH`; fresh global and project installs with a negative fixture;
  and upstream OpenSpec behaviour unchanged. The results are recorded by the
  operator, because no conductor can drive its own acceptance run.
- Add no feature, no telemetry implementation, no scheduler, no soak, no
  nested-orchestrator harness, and no compatibility shim.

## Capabilities

### New Capabilities

None. This change introduces no capability.

### Modified Capabilities

None. This is a documentation-and-verification change with no observable
requirement delta, so `.openspec.yaml` declares `skip_specs: true` and the change
carries no delta spec. The five capabilities the plan associates with this node —
`conductor-delegation-contract`, `plan-handoff-gate`, `plan-authoring-guidance`,
`archive-commit-hygiene`, and `phase-agent-generation` — are satisfied here by
correcting the documentation and recording the verification; no requirement text
changes, and `openspec/specs/` is not touched.

## Impact

- **Documentation only** for the implementable half: `README.md`, `AGENTS.md`,
  `docs/adapters.md`, `models.example.toml`, `skills/opsx-controller/SKILL.md`,
  and `skills/opsx-controller/references/adapters.md`.
- **Evidence artifact:** `openspec/changes/reconcile-agent-first-documentation-and-verify-execution/acceptance.md`
  records the operator-run acceptance results. It is evidence, not a spec delta.
- **No source, test, installer, generator, plan, or specification change.** No
  file under `openspec/specs/`, `lib/`, `scripts/`, `adapters/*/install.sh`, or
  `tests/` is edited; the change asserts the post-retirement behaviour rather
  than altering it.
- **Operator work, not conductor work:** the four acceptance executions require
  separate operator sessions in disposable repositories. The change's own
  success parameters are not claimed until those sessions are recorded, and any
  behavioural defect found there is reported as a blocking finding or an explicit
  follow-up, never as a silent orchestration change.
- **Carry-forward, not repair:** residual stale prose in the retired compile and
  supervision capabilities is recorded as a carry-forward item naming its
  archived origin. It is not a task, requirement, or accepted deferral of this
  change.
