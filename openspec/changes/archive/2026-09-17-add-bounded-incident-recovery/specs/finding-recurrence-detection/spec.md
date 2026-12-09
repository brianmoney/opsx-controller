## MODIFIED Requirements

### Requirement: Reaching the recurrence ceiling halts the change for triage

The orchestrator SHALL halt a change, rather than dispatch another implement
round, when `finding_recurrence_limit` is greater than zero and any locus
reaches that recurrence count. It SHALL mark the change failed and SHALL record
a distinct result value identifying recurrence as the cause.

The recorded reason SHALL name the offending locus and the rounds in which it
was cited, so an operator can judge a false positive without reading stage
logs.

The recurrence result SHALL be treated as non-retryable, consistent with the
existing no-progress ceiling.

Recurrence halting SHALL be evaluated only after a failing review verdict, and
SHALL NOT prevent a passing review from advancing the change to archive.

For a registered supervised job, reaching the ceiling SHALL route the change to
bounded incident recovery instead of immediately treating it as terminal: a
recurring-findings incident SHALL be recorded under a stable attempt signature,
the change SHALL not dispatch another ordinary implement round while recovery
is pending, and the change SHALL be marked failed with the recurrence result
only when recovery escalates or its bounded attempts are exhausted. A
recurrence whose recovery resolves SHALL return the change to the normal
implement/review loop under that loop's existing authorities.

For an unsupervised, unregistered run, reaching the ceiling SHALL keep the
existing behavior: the change is marked failed with the recurrence result and
no recovery is attempted.

#### Scenario: Ceiling reached stops further rounds

- **WHEN** `finding_recurrence_limit` is `3`, a review fails, and a locus
  reaches its third citing round
- **THEN** the change is marked failed with a recurrence-specific result and
  no further implement dispatch occurs for it

#### Scenario: Halt reason identifies the stall

- **WHEN** a change is halted for recurrence
- **THEN** the recorded reason names the locus and the rounds in which it was
  cited by a blocking finding

#### Scenario: Passing review is unaffected by recurrence history

- **WHEN** a locus has been cited in as many rounds as the ceiling but the
  current review verdict passes the gate
- **THEN** the change advances to archive and is not halted

#### Scenario: Recurrence result is not retried

- **WHEN** an unsupervised change has been halted for recurrence and the run is
  resumed
- **THEN** that change is not automatically returned to the implement phase

#### Scenario: A supervised recurrence routes to bounded recovery

- **WHEN** a change in a registered supervised job reaches the recurrence
  ceiling after a failing review
- **THEN** a recurring-findings incident is recorded under a stable attempt
  signature, the change is routed to bounded incident recovery, and it is not
  immediately marked failed

#### Scenario: A recovered recurrence returns to the loop

- **WHEN** a recurring-findings incident is resolved by a primary-chosen,
  independently verified repair
- **THEN** the change returns to the existing implement/review loop and
  recurrence halting is not applied

#### Scenario: Exhausted recovery marks the change failed

- **WHEN** a recurring-findings incident's recovery escalates or its bounded
  attempts are exhausted
- **THEN** the change is marked failed with the recurrence result and its
  recorded reason identifying the offending locus and rounds
