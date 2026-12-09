## Purpose

Define how `opsx-plan` drives OpenCode plan runs by directly dispatching
bounded implement, review, and archive phase workers per change, owning the
per-phase state and logs instead of delegating to a nested controller.

## Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. No requirement SHALL require `opsx-plan` or `opsx-run` to dispatch an OpenCode worker, select a stage model, compile a Markdown plan, run a single change, report a permission denial, reuse a warm fix session, or drive a supervised session bridge.

The OpenCode execution surface is the model-level `opsx-orchestrator` and its eight native agents, whose generation and installation `phase-agent-generation` and `shared-orchestrator-installation` own.

#### Scenario: No deterministic OpenCode dispatch is required

- **WHEN** an operator runs a plan under OpenCode
- **THEN** the dispatch is the model-level orchestrator's own agent invocation, and no requirement names a stage invoke or a compiled manifest
