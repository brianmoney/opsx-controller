# plan-operator-cli Specification

## Purpose
This capability now constrains the absence of an operator CLI: no `opsx-plan` command surface, subcommand, flag, exit-code contract, or operator documentation SHALL be required, and the capability SHALL NOT be reintroduced as an alias, shim, or compatibility wrapper.

## Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. There SHALL be no `opsx-plan`
command surface: no subcommand, flag, exit-code contract, plan resolution order,
batch gate, reset, log, model-inspection, doctor, notification, lock, or autopilot
behaviour SHALL be required, and no operator documentation SHALL describe one.

This capability SHALL NOT be reintroduced as an alias, a shim, or a compatibility
wrapper.

#### Scenario: No operator CLI is required

- **WHEN** an operator wants to start, inspect, gate, or resume a plan run
- **THEN** no requirement names an `opsx-plan` subcommand, and the documented route is the model-level orchestrator and the upstream OpenSpec commands

#### Scenario: No compatibility alias exists

- **WHEN** a tool or document still refers to `opsx-plan`
- **THEN** no requirement obliges the repository to provide it, and the reference is stale documentation rather than a supported surface
