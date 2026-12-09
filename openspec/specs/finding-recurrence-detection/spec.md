# finding-recurrence-detection Specification

## Purpose

Detect when a change is stuck re-reporting the same review finding across
rounds, and halt it for operator triage before the orchestrator burns further
implement/review cycles on a locus that never actually gets fixed.

## Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. No requirement SHALL require per-round finding persistence in controller state, locus normalization, a recurrence counter, a recurrence ceiling, a prior-loci field, or a structured-findings degradation path.

Review convergence is owned by `plan-handoff-gate` and `reviewer-corrective-handoff`: a blocker is identified by its stable `blocker_id`, classified, and closed only by a strict-subset shrink with named closure evidence.

#### Scenario: No recurrence counter is required

- **WHEN** the same locus is reported in two rounds of one change
- **THEN** no requirement asks for a recurrence count or ceiling, and convergence is judged by the blocker set and its closure evidence
