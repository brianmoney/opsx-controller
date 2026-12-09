## Purpose

Define plan-controlled promotion of implement dispatches to a dedicated escalation model after repeated review failures.

## Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. There SHALL be no review-failure escalation threshold, no `implementer_escalation` role requirement, no escalation model swap at dispatch, and no escalation state or telemetry attribution requirement.

Model selection is owned by `adapter-model-configuration`, whose supported surface is the four native roles. A configuration that still defines an escalation role key SHALL remain readable and SHALL NOT reject the file.

#### Scenario: No escalation threshold is required

- **WHEN** a plan declares no escalation threshold
- **THEN** no requirement treats that as a missing setting and no stage swaps its model on a failed review

#### Scenario: A stale escalation role key is inert

- **WHEN** a configuration file still defines `implementer_escalation`
- **THEN** the file remains readable, the role resolves generically, and no requirement obliges any dispatch to consume it
