# Plan Watch Handoff Visibility

## Purpose

Make reviewer verdicts and worker handoffs visible while preserving the
followed stage log exactly as emitted.

## Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. No log watcher, review-verdict banner, handoff banner, fix-prompt wrapper, or follow-mode stream SHALL be required, and no requirement SHALL require a surface that observes a deterministic run's logs.

Observability of a native run is the orchestrator's stage reply, its six-field run-ledger row, and its evidence paths, which `plan-handoff-gate` owns.

#### Scenario: No watcher surface is required

- **WHEN** an operator wants to see a review verdict or a corrective handoff during a run
- **THEN** no requirement names a watcher, and the stages report the verdict, the handoff, and the evidence path in their replies
