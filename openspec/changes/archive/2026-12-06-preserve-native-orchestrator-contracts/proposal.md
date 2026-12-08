# Proposal: preserve-native-orchestrator-contracts

## Why

This change implements **phase 1 change 1** of the approved
`openspec/plans/agent-first-architecture-overhaul-plan.md`. The plan's first
node exists because every later node edits the surfaces that today carry the
native orchestrator's behaviour: the shared contract, the agent bodies, the
generator, the installers, and finally the legacy runtime removal. Those edits
are meant to preserve behaviour, but the behaviour currently lives in prose.
Nothing executable fails when a later edit quietly adds a stage, changes tier
precedence, merges an explicit human-gate value with the plan's list, makes the
reviewer the writer's own session, or drops archiver content proof.

Pinning the contracts first turns each planned refactor from "the prose still
reads correctly" into "a test fails if this behaviour changed". The plan states
this ordering explicitly, and the plan's overall completion criterion 9 requires
the native semantics to behave as the baseline coverage pins them.

## What Changes

- Add regression coverage only, under `tests/adapters/`. No production source,
  agent instruction, installer, generator, or spec requirement changes.
- Extend the existing pure fixtures (`convergence_fixture.py`,
  `handoff_fixture.py`, `split_fixture.py`) where a pinned decision is already
  modelled, and add one small pure fixture for the run-mode, stage-set, tier,
  ledger, and permission-denial decisions that no existing fixture owns.
- Extend the existing contract tests
  (`test_plan_orchestrator_contract.py`, `test_plan_handoff_gate.py`,
  `test_adaptive_plan_splitting.py`, `test_plan_convergence_controls.py`) so the
  pinned decisions are proved by deterministic cases as well as by prose checks.
- Add static checks over the hand-authored installed artifacts where they are
  cheap and deterministic: the eight native agent files, their frontmatter
  permissions, and their tool lists. Nothing asserts live model output.
- Add no dispatch harness, scheduler, simulator, ledger writer, or soak. The
  fixtures model decisions; they never spawn an agent.

## Capabilities

### New Capabilities

None. This change introduces no capability and no requirement.

### Modified Capabilities

None. This is a tests-only change with no observable behaviour delta, so its
`.openspec.yaml` declares `skip_specs: true` and it carries no delta spec. The
four capabilities the plan associates with this node —
`conductor-delegation-contract`, `plan-handoff-gate`,
`adaptive-plan-splitting`, and `reviewer-corrective-handoff` — are pinned here
in tests only. Their spec edits are owned by later changes (change 2 for
`adaptive-plan-splitting`, changes 4 and 5 for
`conductor-delegation-contract`, change 7 for `plan-handoff-gate`, and changes
5 and 7 for `reviewer-corrective-handoff`).

## Impact

- **Tests:** `tests/adapters/` only — new test modules and fixture helpers, plus
  additions to the four existing contract test modules. `tests/adapters/` is an
  existing package with `__init__.py`, so discovery sees the new modules.
- **Source, agents, installers, runtime, specs:** unchanged. No file under
  `openspec/specs/` is edited, and no installed artifact is regenerated or
  installed by this change.
- **Deployment:** none. This change does not require a reinstall or a fresh
  session because it changes no agent body and no installed asset.
- **Validation:** `python3 -m unittest discover -t . -s tests`,
  `node tests/opencode/test-opsx-usage-emitter.js`, and
  `openspec validate --all --strict` continue to pass.

## Out of Scope

Changing any agent instruction, runtime module, installer, generator, or live
spec requirement; authoring a capability delta; adding a new ledger, harness,
scheduler, or dispatch simulator; asserting model output quality or prompt
efficacy; archiving or committing.
