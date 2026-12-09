## REMOVED Requirements

### Requirement: The watcher renders a review verdict banner

**Reason**: This requirement describes `scripts/opsx-watch-plan`: its review-verdict banner, its stage handoff banner, its fix-prompt wrapping, and its follow-mode stream. The script is deleted by this change, so there is no watcher to render into.

**Migration**: None. `opsx-orchestrator` reports the review verdict, the corrective handoff, and the handoff record in its own stage reply and run ledger; no log-following surface is supported.

### Requirement: The watcher renders a stage handoff banner on log switch

**Reason**: This requirement describes `scripts/opsx-watch-plan`: its review-verdict banner, its stage handoff banner, its fix-prompt wrapping, and its follow-mode stream. The script is deleted by this change, so there is no watcher to render into.

**Migration**: None. `opsx-orchestrator` reports the review verdict, the corrective handoff, and the handoff record in its own stage reply and run ledger; no log-following surface is supported.

### Requirement: Fix prompts are wrapped on their section markers

**Reason**: This requirement describes `scripts/opsx-watch-plan`: its review-verdict banner, its stage handoff banner, its fix-prompt wrapping, and its follow-mode stream. The script is deleted by this change, so there is no watcher to render into.

**Migration**: None. `opsx-orchestrator` reports the review verdict, the corrective handoff, and the handoff record in its own stage reply and run ledger; no log-following surface is supported.

### Requirement: Banner rendering degrades for width and non-TTY output

**Reason**: This requirement describes `scripts/opsx-watch-plan`: its review-verdict banner, its stage handoff banner, its fix-prompt wrapping, and its follow-mode stream. The script is deleted by this change, so there is no watcher to render into.

**Migration**: None. `opsx-orchestrator` reports the review verdict, the corrective handoff, and the handoff record in its own stage reply and run ledger; no log-following surface is supported.

### Requirement: Banner rendering is additive to the followed stream

**Reason**: This requirement describes `scripts/opsx-watch-plan`: its review-verdict banner, its stage handoff banner, its fix-prompt wrapping, and its follow-mode stream. The script is deleted by this change, so there is no watcher to render into.

**Migration**: None. `opsx-orchestrator` reports the review verdict, the corrective handoff, and the handoff record in its own stage reply and run ledger; no log-following surface is supported.

### Requirement: A followed log is emitted exactly once

**Reason**: This requirement describes `scripts/opsx-watch-plan`: its review-verdict banner, its stage handoff banner, its fix-prompt wrapping, and its follow-mode stream. The script is deleted by this change, so there is no watcher to render into.

**Migration**: None. `opsx-orchestrator` reports the review verdict, the corrective handoff, and the handoff record in its own stage reply and run ledger; no log-following surface is supported.

## ADDED Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. No log watcher, review-verdict banner, handoff banner, fix-prompt wrapper, or follow-mode stream SHALL be required, and no requirement SHALL require a surface that observes a deterministic run's logs.

Observability of a native run is the orchestrator's stage reply, its six-field run-ledger row, and its evidence paths, which `plan-handoff-gate` owns.

#### Scenario: No watcher surface is required

- **WHEN** an operator wants to see a review verdict or a corrective handoff during a run
- **THEN** no requirement names a watcher, and the stages report the verdict, the handoff, and the evidence path in their replies

