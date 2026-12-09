## REMOVED Requirements

### Requirement: A plan key sets the review-failure threshold for implementer escalation

**Reason**: This requirement describes the deterministic runner's review-failure escalation: the plan key that set the threshold, the escalation trigger, the implementer model swap at dispatch, and the escalation role under the supervised policy check. The runner, the plan keys it read, and the escalation roles are all deleted by this change.

**Migration**: None. The native route has no escalation role and no review-failure threshold. A plan may not configure one, and `adapter-model-configuration` keeps only the four native roles as the supported surface.

### Requirement: Escalation is triggered by failed reviews only

**Reason**: This requirement describes the deterministic runner's review-failure escalation: the plan key that set the threshold, the escalation trigger, the implementer model swap at dispatch, and the escalation role under the supervised policy check. The runner, the plan keys it read, and the escalation roles are all deleted by this change.

**Migration**: None. The native route has no escalation role and no review-failure threshold. A plan may not configure one, and `adapter-model-configuration` keeps only the four native roles as the supported surface.

### Requirement: Escalation swaps the implementer model environment variable at dispatch

**Reason**: This requirement describes the deterministic runner's review-failure escalation: the plan key that set the threshold, the escalation trigger, the implementer model swap at dispatch, and the escalation role under the supervised policy check. The runner, the plan keys it read, and the escalation roles are all deleted by this change.

**Migration**: None. The native route has no escalation role and no review-failure threshold. A plan may not configure one, and `adapter-model-configuration` keeps only the four native roles as the supported surface.

### Requirement: A configured threshold without an escalation model fails closed

**Reason**: This requirement describes the deterministic runner's review-failure escalation: the plan key that set the threshold, the escalation trigger, the implementer model swap at dispatch, and the escalation role under the supervised policy check. The runner, the plan keys it read, and the escalation roles are all deleted by this change.

**Migration**: None. The native route has no escalation role and no review-failure threshold. A plan may not configure one, and `adapter-model-configuration` keeps only the four native roles as the supported surface.

### Requirement: Escalation status is observable in state and telemetry

**Reason**: This requirement describes the deterministic runner's review-failure escalation: the plan key that set the threshold, the escalation trigger, the implementer model swap at dispatch, and the escalation role under the supervised policy check. The runner, the plan keys it read, and the escalation roles are all deleted by this change.

**Migration**: None. The native route has no escalation role and no review-failure threshold. A plan may not configure one, and `adapter-model-configuration` keeps only the four native roles as the supported surface.

### Requirement: The threshold key is documented as behavioral rather than ignored

**Reason**: This requirement describes the deterministic runner's review-failure escalation: the plan key that set the threshold, the escalation trigger, the implementer model swap at dispatch, and the escalation role under the supervised policy check. The runner, the plan keys it read, and the escalation roles are all deleted by this change.

**Migration**: None. The native route has no escalation role and no review-failure threshold. A plan may not configure one, and `adapter-model-configuration` keeps only the four native roles as the supported surface.

### Requirement: Under supervision the escalation role is subject to the allowlist policy check

**Reason**: This requirement describes the deterministic runner's review-failure escalation: the plan key that set the threshold, the escalation trigger, the implementer model swap at dispatch, and the escalation role under the supervised policy check. The runner, the plan keys it read, and the escalation roles are all deleted by this change.

**Migration**: None. The native route has no escalation role and no review-failure threshold. A plan may not configure one, and `adapter-model-configuration` keeps only the four native roles as the supported surface.

## ADDED Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. There SHALL be no review-failure escalation threshold, no `implementer_escalation` role requirement, no escalation model swap at dispatch, and no escalation state or telemetry attribution requirement.

Model selection is owned by `adapter-model-configuration`, whose supported surface is the four native roles. A configuration that still defines an escalation role key SHALL remain readable and SHALL NOT reject the file.

#### Scenario: No escalation threshold is required

- **WHEN** a plan declares no escalation threshold
- **THEN** no requirement treats that as a missing setting and no stage swaps its model on a failed review

#### Scenario: A stale escalation role key is inert

- **WHEN** a configuration file still defines `implementer_escalation`
- **THEN** the file remains readable, the role resolves generically, and no requirement obliges any dispatch to consume it

