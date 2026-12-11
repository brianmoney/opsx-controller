# task-completeness-gates Specification

## Purpose

Ensures an `opsx-plan` run never reaches archive with incomplete automatable
work, while giving operator-only manual-verification tasks a first-class
marker so they no longer trap a run in an implement-review-archive failure
loop.

## Requirements

### Requirement: Manual task marker convention

A task line in a change's `tasks.md` whose text ends with the marker
`(manual)` (case-insensitive) SHALL be classified as an operator-only manual
task. Any other task line SHALL be classified as automatable. Task counting
and completeness gates across the controller and all worker prompts SHALL
use this same classification, so a task is treated identically at implement,
review, and archive time.

#### Scenario: Marked task is manual

- **WHEN** a tasks file contains `- [ ] 4.2 Plant a malformed artifact and
  run the live jobs (manual)`
- **THEN** task 4.2 is classified as manual everywhere task completeness is
  evaluated

#### Scenario: Unmarked task is automatable

- **WHEN** a tasks file contains `- [ ] 1.3 Add a regression test`
- **THEN** task 1.3 is classified as automatable everywhere task
  completeness is evaluated

### Requirement: Controller gates implement advancement on task completeness

When an implement worker returns `status=implemented` with one or more unchecked
automatable tasks remaining, the controller SHALL NOT advance the change to
review. It SHALL re-enter implement with a corrective prompt naming the remaining
automatable task ids, consuming the change's normal round budget, and SHALL fail
the change with a reason naming those ids when the budget is exhausted. When
every remaining unchecked task is manual, it SHALL advance to review normally.

#### Scenario: Implemented with automatable tasks remaining

- **WHEN** implement returns `status=implemented` and unchecked automatable
  tasks remain in the change's tasks file
- **THEN** the change re-enters implement with a corrective prompt naming
  those task ids instead of advancing to review

#### Scenario: Round budget exhausted with automatable tasks remaining

- **WHEN** implement keeps returning `status=implemented` with unchecked
  automatable tasks until the round budget is exhausted
- **THEN** the controller fails the change with a reason naming the
  remaining task ids

#### Scenario: Only manual tasks remaining

- **WHEN** implement returns `status=implemented` and every unchecked task
  in the change's tasks file is marked manual
- **THEN** the change advances to review in the same round

#### Scenario: Accepted scoped-out follow-up does not consume a round

- **WHEN** every active automatable task is checked and an explicitly accepted nonessential deferral is recorded as an identified plain follow-up with the current scope/specs reconciled
- **THEN** the completeness gate advances to review without a retry for that follow-up
- **AND** the deferred work is disclosed as unimplemented rather than counted as completed or manual

#### Scenario: A deferral label does not waive an active task

- **WHEN** an active automatable task remains unchecked even though its text or worker summary labels it deferred
- **THEN** the task-completeness gate still prevents advancement

### Requirement: Reviewer enforces task completeness

When the reviewer input reports fewer complete tasks than total tasks, the
reviewer SHALL inspect the change's tasks file and SHALL return `verdict=fail`
with a blocking finding per unchecked automatable task, citing the tasks file as
locus. Unchecked tasks marked manual SHALL NOT produce findings on their own, and
the reviewer SHALL NOT return `verdict=pass` while unchecked automatable tasks
remain.

#### Scenario: Incomplete automatable task fails review

- **WHEN** the reviewer input header reports `TASK_COUNTS: 8/9` and the one
  unchecked task is not marked manual
- **THEN** the reviewer returns `verdict=fail` with a finding naming the
  unchecked task

#### Scenario: Only manual tasks unchecked passes the completeness gate

- **WHEN** the reviewer input header reports `TASK_COUNTS: 8/9` and the one
  unchecked task is marked manual
- **THEN** the unchecked task alone does not cause a failing verdict

#### Scenario: Accepted deferral is disclosed without failing review

- **WHEN** a nonessential requirement is explicitly accepted for deferral with reason, impact, follow-up, and acceptance reference and the current scope/specs/tasks reflect that agreement
- **THEN** the reviewer discloses it without adding it to `finding_counts`, `findings`, or `fix_prompt`
- **AND** the deferral alone does not force another implementation round

#### Scenario: Required guarantees cannot be deferred by a worker label

- **WHEN** the implementation lacks behavior essential to the agreed acceptance scope or a claimed security/correctness guarantee
- **THEN** the reviewer records the missing accepted-scope behavior as a blocking finding even if the worker calls it deferred

### Requirement: Archiver exempts manual tasks and reports an operator checklist

The archiver's fail-closed unchecked-task gate SHALL apply only to
automatable tasks: an unchecked task marked manual SHALL NOT block archive.
When a change is archived with pending manual tasks, the archive result
SHALL surface those tasks to the operator as a post-archive checklist. An
unchecked automatable task SHALL still block archive with a blocked result
whose retry outlook reflects that a content change is required.

#### Scenario: Manual-only remainder archives cleanly

- **WHEN** the archiver runs for a change whose only unchecked tasks are
  marked manual
- **THEN** the archive proceeds and its result lists the pending manual
  tasks as an operator checklist

#### Scenario: Unchecked automatable task still blocks archive

- **WHEN** the archiver runs for a change with an unchecked task not marked
  manual
- **THEN** the archiver returns a blocked result naming the unchecked task

### Requirement: Implementer reports verified round progress without self-certifying change completeness

The implementer worker contract SHALL define `status=implemented` as reporting
verified work completed in the current round, even when additional active
automatable tasks remain. It SHALL report the true remaining tasks and counts and
SHALL NOT check a task until its required work is implemented and supported by
applicable evidence. The controller SHALL independently apply the existing
task-completeness gate before advancing to review.

#### Scenario: A round completes verified partial work

- **WHEN** an implement worker completes and verifies its planned work for the round and further active automatable tasks remain
- **THEN** it may return `status=implemented` with those tasks in `remaining_tasks` and accurate counts
- **AND** the controller still prevents review advancement until active automatable work is complete

#### Scenario: A hard blocker prevents further implementation

- **WHEN** an unclear requirement, conflicting handoff, or unworkable environment stops further progress
- **THEN** the implementer returns `status=blocked` naming that blocker

#### Scenario: Manual task left pending

- **WHEN** an implement worker completes all automatable tasks and only a
  manual task remains unchecked
- **THEN** it returns `status=implemented` with the manual task listed in
  `remaining_tasks`

### Requirement: An accepted deferral is recorded and does not consume the gate

An explicitly accepted deferral SHALL be reflected in the current agreed
scope/specs and retained as an identified plain follow-up entry rather than an
active task checkbox. That entry SHALL retain the requirement or task id, reason,
impact, follow-up, and accepting agreement/scope reference. Such a scoped-out
follow-up SHALL NOT count as an unchecked automatable task or force a retry
solely because its work is unimplemented.

#### Scenario: An accepted deferral is not an open task

- **WHEN** a deferral is accepted with its reason, impact, follow-up, and
  acceptance reference recorded against the current scope
- **THEN** the change carries it as a plain follow-up entry and the controller
  does not re-enter implement for it

### Requirement: A deferral label does not waive a task gate

Workers SHALL NOT invent acceptance, check deferred work as completed, or misuse
`(manual)` to evade the task-completeness gates. Any still-active unchecked
automatable task SHALL continue to block advancement to review.

#### Scenario: A worker label does not waive the gate

- **WHEN** a worker calls a still-unchecked automatable task deferred without a
  recorded acceptance
- **THEN** the task remains an unchecked automatable task that blocks advancement

### Requirement: The reviewer blocks a gap essential to the accepted scope

The reviewer SHALL assess unimplemented requirements by impact against the current
agreed acceptance scope. A gap SHALL block acceptance when essential to that
scope, correct operation of implemented features, or a required security or
correctness guarantee.

#### Scenario: A gap in the accepted scope blocks review

- **WHEN** the implementation lacks behavior essential to the current agreed
  acceptance scope
- **THEN** the reviewer reports that missing behavior as a blocking finding

### Requirement: An accepted deferral is disclosed without failing review

An explicitly accepted deferral of nonessential work SHALL be disclosed in the
existing result summary or artifact references, not as a `critical`, `warning`, or
`note` finding or corrective `fix_prompt`. A deferral label alone SHALL NOT
establish acceptance or waive a task gate.

#### Scenario: A disclosed deferral adds no finding

- **WHEN** a nonessential deferral with a recorded acceptance is present and the
  remaining automatable work is complete
- **THEN** the reviewer discloses it in the result summary without adding a
  finding or a corrective prompt

### Requirement: A hard blocker stops implementation

The implementer SHALL report `status=blocked` with a reason when a hard blocker
stops further progress, rather than merely because remaining work does not fit in
one round. Manual tasks MAY remain unchecked. Explicitly accepted scoped-out
deferrals SHALL be recorded as plain follow-ups and disclosed honestly; they SHALL
NOT be represented as completed work.

#### Scenario: An unclear requirement blocks the round

- **WHEN** an unclear requirement stops further implementation
- **THEN** the implementer returns `status=blocked` naming that blocker instead of
  `status=implemented`
