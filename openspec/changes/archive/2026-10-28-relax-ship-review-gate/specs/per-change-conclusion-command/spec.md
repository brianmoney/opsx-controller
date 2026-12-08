## MODIFIED Requirements

### Requirement: Gates fail closed and the review loop is bounded

The command SHALL treat `openspec validate <change> --strict` as the
post-authoring format gate and SHALL NOT treat it as evidence that tasks are
complete. Task checkboxes SHALL remain the completion gate, with lines ending in
`(manual)` exempt and surfaced to the operator as a checklist.

The command SHALL require a fresh review before archive. A `critical` review
finding SHALL be blocking and SHALL loop back through implementation, then
verification, then a **fresh** review — in that order — carrying the complete
corrective handoff, and SHALL be bounded by an explicit finite retry budget.
`warning` and `note` findings SHALL be advisory: they SHALL NOT block archive on
their own, and the conductor SHALL record them in its final delegation ledger as
the run's notes when it archives despite them. The conductor MAY spend a
corrective round on an advisory finding it judges material, within the retry
budget, but SHALL NOT be required to. A reviewer verdict of `fail` whose only
findings are `warning` or `note` SHALL be treated as advisory.

The retry budget SHALL be conductor-local and in-memory only, with a documented
default of `3`, an optional inline `RETRIES: <n>` input that must be an integer
of at least `1`, a maximum of `10` to which larger parsed values are clamped, an
explicit counter initialized to `0` that is incremented once per corrective
implementation round, and an exhaustion report that names the counter value, the
limit, the limit source, the remaining findings, and the unchecked tasks when
the budget is exhausted. A missing, non-integer, or less-than-one `RETRIES:`
value SHALL be a usage error that dispatches no sub-agent. A stale verification
or a stale review SHALL NOT advance a stage, and verification SHALL NOT
substitute for a fresh review.

The command SHALL require delta-spec synchronization to complete before the
archive move, and SHALL stop without moving the change when a sync is partial or
fails.

#### Scenario: A passing format gate is not task completion

- **WHEN** `openspec validate <change> --strict` passes while the change still has unchecked non-manual tasks
- **THEN** the command does not advance to archive and instead dispatches implementation for the remaining tasks

#### Scenario: Review findings loop back with the handoff

- **WHEN** the delegated reviewer returns a `critical` finding and the retry counter is below the limit
- **THEN** the conductor increments the counter and dispatches implementation with the complete corrective handoff, then verification, then a fresh review

#### Scenario: Advisory findings do not block archive

- **WHEN** a fresh review returns only `warning` and `note` findings, even with a `fail` verdict, and the remaining gates pass
- **THEN** the conductor archives the change and lists those findings as notes in its final delegation ledger

#### Scenario: Advisory finding may be corrected at the conductor's discretion

- **WHEN** a fresh review returns an advisory finding the conductor judges material and the retry counter is below the limit
- **THEN** the conductor may dispatch one corrective round, consuming one retry unit, then verification and a fresh review

#### Scenario: Retry budget is exhausted

- **WHEN** a fresh review returns a blocking `critical` finding and the retry counter has reached the limit
- **THEN** the conductor stops and emits the exhaustion report with the counter, the limit, the limit source, the remaining findings, and the unchecked tasks

#### Scenario: Failed sync stops the archive

- **WHEN** delta-spec synchronization into the main specs is partial or fails
- **THEN** the command stops and the change root remains in place so the archive step can be retried
