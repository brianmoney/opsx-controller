## Purpose

Define the conduct contract for a model-level conductor — an agent that holds no
edit or shell capability and drives an OpenSpec change or plan to conclusion by
delegating every unit of work to sub-agents under those sub-agents' own
configured permission rules.

This capability covers the model-level route: `opsx-orchestrator` driving a
named plan or a standalone change. The deterministic `opsx-plan` / `opsx-run`
runtime is not a conductor and is out of scope. The former `/opsx-ship`
per-change conductor has been retired and is not a supported route; no conduct
contract for it is stated here or anywhere else.

## ADDED Requirements

### Requirement: The conductor contract covers the two supported model-level routes

The conductor contract SHALL cover exactly two supported routes: a named
Markdown implementation plan, and a standalone already-authored change selected
by slug. Both SHALL be driven by `opsx-orchestrator`, one change at a time, in
dependency order for a plan.

The retired `/opsx-ship` per-change conductor SHALL NOT be a supported route and
SHALL NOT be restated as one by this capability. No conductor requirement here
SHALL describe, authorize, install, or require it. Per-change propose, apply,
archive, and verify work outside a plan run SHALL route to the upstream OpenSpec
commands and skills rather than to a controller-owned conductor.

#### Scenario: Only the two native routes are conductor routes

- **WHEN** an operator selects a model-level conductor route
- **THEN** the offered routes are a named Markdown plan and a standalone
  already-authored change, and no per-change `/opsx-ship` route is offered

#### Scenario: Per-change work routes upstream

- **WHEN** one change needs propose, apply, archive, or verify work outside a
  plan run
- **THEN** the instruction names the upstream OpenSpec commands and skills, and
  no conductor command is reached for that work
