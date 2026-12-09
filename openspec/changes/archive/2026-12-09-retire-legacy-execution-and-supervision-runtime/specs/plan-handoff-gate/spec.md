## MODIFIED Requirements

### Requirement: The contract covers the approved model-level standalone route

This handoff contract SHALL apply to both forms of the approved model-level path:
a named plan, and a standalone change driven by a configured `opsx-orchestrator`
invocation with `START_CHANGE: <change-id>`, or `CHANGE: <change-id>` with no
plan. A standalone change SHALL run the same stages and the same handoff, with no
compiled manifest, no mandatory split, and no plan-at-`HEAD` requirement.

The model-level orchestrator SHALL be the only execution authority this contract
names. This contract SHALL NOT refer to a deterministic runtime or a separate
conductor as an alternative route, because `opsx-plan`, `opsx-run`,
`opsx-watch-plan`, and `/opsx-ship` are deleted and no requirement SHALL ask for
one of them in place of the orchestrator.

The effective acceptance tier SHALL resolve as the selected node’s
`**Acceptance:**` override, then the explicit invocation value, then the plan
frontmatter’s `acceptance` value, then the default `poc`. A plan acceptance
defaulting to `poc` SHALL NOT remove a mandatory gate, and no node override,
invocation value, plan, tier, split, or operator convenience SHALL lower a
mandatory or human gate.

#### Scenario: A standalone change uses the same handoff
- **WHEN** `opsx-orchestrator` is invoked with `START_CHANGE` and no plan
- **THEN** it drives the same stages and handoff, and `plan-at-head` passes because
  no plan was named

#### Scenario: Acceptance resolves node, then invocation, then plan, then poc
- **WHEN** a node declares `**Acceptance:** phase`, the invocation supplies no
  tier, and the plan records `acceptance: release`
- **THEN** `phase` governs the node and the mandatory gates at that tier still
  apply

#### Scenario: A lower tier never removes a mandatory gate
- **WHEN** a node override or invocation value resolves to `poc`
- **THEN** mandatory and human gates still apply unchanged

#### Scenario: No retired route is offered as the standalone path
- **WHEN** the contract is read for how to run one already-authored change
- **THEN** it names the configured `opsx-orchestrator` invocation only, and offers
  no deterministic executable or legacy conductor as an alternative
