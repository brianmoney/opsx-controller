## REMOVED Requirements

### Requirement: Reviews persist their findings per round in controller state

**Reason**: This requirement describes the controller's per-round finding persistence, locus normalization, recurrence counting, recurrence ceiling, and the prior-loci handoff between review rounds - all recorded in `lib/orchestrator/state.py` and dispatched by the deterministic runner. Both are deleted by this change.

**Migration**: None. `opsx-orchestrator` identifies a blocker by stable `blocker_id` and closes it through the proper-subset convergence rule in `plan-handoff-gate`, which is preserved; there is no separate recurrence counter and no recurrence ceiling.

### Requirement: The orchestrator derives finding identity by normalizing loci

**Reason**: This requirement describes the controller's per-round finding persistence, locus normalization, recurrence counting, recurrence ceiling, and the prior-loci handoff between review rounds - all recorded in `lib/orchestrator/state.py` and dispatched by the deterministic runner. Both are deleted by this change.

**Migration**: None. `opsx-orchestrator` identifies a blocker by stable `blocker_id` and closes it through the proper-subset convergence rule in `plan-handoff-gate`, which is preserved; there is no separate recurrence counter and no recurrence ceiling.

### Requirement: Recurrence is counted per locus across distinct rounds

**Reason**: This requirement describes the controller's per-round finding persistence, locus normalization, recurrence counting, recurrence ceiling, and the prior-loci handoff between review rounds - all recorded in `lib/orchestrator/state.py` and dispatched by the deterministic runner. Both are deleted by this change.

**Migration**: None. `opsx-orchestrator` identifies a blocker by stable `blocker_id` and closes it through the proper-subset convergence rule in `plan-handoff-gate`, which is preserved; there is no separate recurrence counter and no recurrence ceiling.

### Requirement: A plan key sets the finding-recurrence ceiling

**Reason**: This requirement describes the controller's per-round finding persistence, locus normalization, recurrence counting, recurrence ceiling, and the prior-loci handoff between review rounds - all recorded in `lib/orchestrator/state.py` and dispatched by the deterministic runner. Both are deleted by this change.

**Migration**: None. `opsx-orchestrator` identifies a blocker by stable `blocker_id` and closes it through the proper-subset convergence rule in `plan-handoff-gate`, which is preserved; there is no separate recurrence counter and no recurrence ceiling.

### Requirement: Reaching the recurrence ceiling halts the change for triage

**Reason**: This requirement describes the controller's per-round finding persistence, locus normalization, recurrence counting, recurrence ceiling, and the prior-loci handoff between review rounds - all recorded in `lib/orchestrator/state.py` and dispatched by the deterministic runner. Both are deleted by this change.

**Migration**: None. `opsx-orchestrator` identifies a blocker by stable `blocker_id` and closes it through the proper-subset convergence rule in `plan-handoff-gate`, which is preserved; there is no separate recurrence counter and no recurrence ceiling.

### Requirement: Review dispatch carries the prior round's finding loci

**Reason**: This requirement describes the controller's per-round finding persistence, locus normalization, recurrence counting, recurrence ceiling, and the prior-loci handoff between review rounds - all recorded in `lib/orchestrator/state.py` and dispatched by the deterministic runner. Both are deleted by this change.

**Migration**: None. `opsx-orchestrator` identifies a blocker by stable `blocker_id` and closes it through the proper-subset convergence rule in `plan-handoff-gate`, which is preserved; there is no separate recurrence counter and no recurrence ceiling.

### Requirement: Reviews without structured findings degrade safely

**Reason**: This requirement describes the controller's per-round finding persistence, locus normalization, recurrence counting, recurrence ceiling, and the prior-loci handoff between review rounds - all recorded in `lib/orchestrator/state.py` and dispatched by the deterministic runner. Both are deleted by this change.

**Migration**: None. `opsx-orchestrator` identifies a blocker by stable `blocker_id` and closes it through the proper-subset convergence rule in `plan-handoff-gate`, which is preserved; there is no separate recurrence counter and no recurrence ceiling.

## ADDED Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. No requirement SHALL require per-round finding persistence in controller state, locus normalization, a recurrence counter, a recurrence ceiling, a prior-loci field, or a structured-findings degradation path.

Review convergence is owned by `plan-handoff-gate` and `reviewer-corrective-handoff`: a blocker is identified by its stable `blocker_id`, classified, and closed only by a strict-subset shrink with named closure evidence.

#### Scenario: No recurrence counter is required

- **WHEN** the same locus is reported in two rounds of one change
- **THEN** no requirement asks for a recurrence count or ceiling, and convergence is judged by the blocker set and its closure evidence

