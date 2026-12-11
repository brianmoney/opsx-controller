## MODIFIED Requirements

### Requirement: Review convergence is fix while narrowing

A **fix round** is one scoped corrective implementation dispatch followed by
the fresh review that verifies it; the initial review is not a fix round. The
orchestrator SHALL fix only blocking `introduced_by_diff` findings, and after
the fix and its fresh review SHALL compare the new blocking set with the
previous one by stable blocker identity. An **empty set** — no blocking
finding remains — archives.

#### Scenario: No unchanged-diff guard exists
- **WHEN** the same diff identity recurs without a shrink in the blocking set
- **THEN** there is no unchanged-diff rule that ends the change; the
  fix-while-narrowing decision governs, and only an exhausted wall-clock budget
  stops the run

#### Scenario: Empty accepted set archives
- **WHEN** a fresh review has no blocking finding
- **THEN** the orchestrator archives without another fix round

#### Scenario: A strict-subset shrink continues
- **WHEN** the new blocking set is a proper subset of the previous set and each
  closed blocker has named closure evidence
- **THEN** the orchestrator continues with another scoped fix

#### Scenario: No shrink stops with options
- **WHEN** the blocking set has not shrunk
- **THEN** the orchestrator stops and reports the residual blockers, evidence, and
  operator options

#### Scenario: A renamed or split blocker is not closure
- **WHEN** a prior blocker is renamed or split into several new identities
- **THEN** the change does not count as a proper-subset shrink and the orchestrator
  stops

#### Scenario: A downgraded blocker is not closure
- **WHEN** a blocker leaves the blocking set only because its severity was
  lowered without closure evidence
- **THEN** it does not count as closed

#### Scenario: Operator authorizes more rounds
- **WHEN** the operator explicitly authorizes more fix rounds for one change
- **THEN** the orchestrator records the authorization once and may continue, and
  the authorization does not carry to another change

#### Scenario: No cap override exists
- **WHEN** a run reaches any round or dispatch count
- **THEN** there is no `cap_override` and no numeric cap that can be exceeded,
  and the fix-while-narrowing decision governs

### Requirement: Findings are classified before another fix

Before the orchestrator dispatches another fix, every finding SHALL be
classified as exactly one of: `introduced_by_diff` — the reviewed diff
introduced the observed failure, or newly exposed or worsened an existing
path; `adjacent_scope` — the behavior is real but outside the change's
accepted success parameters; `pre_existing` — the defect predates the reviewed
diff and is not newly exposed or worsened by it.

#### Scenario: An adjacent-scope finding does not earn a fix
- **WHEN** a review reports a real defect in the next slice’s page while the
  active change’s accepted success parameters are met
- **THEN** the finding is classified `adjacent_scope` and does not block or extend
  the active change

#### Scenario: A pre-existing defect is carried forward
- **WHEN** a review reports a defect that predates the diff and the diff neither
  exposes nor worsens it
- **THEN** the orchestrator classifies it `pre_existing` and records a
  carry-forward item

#### Scenario: An introduced defect earns the fix
- **WHEN** the reviewed diff introduces a wrong error envelope for an accepted
  scope case
- **THEN** the finding is classified `introduced_by_diff` and is eligible for a
  scoped fix

#### Scenario: An unknown classification is resolved before a fix
- **WHEN** a reviewer marks `introduced_by_diff: unknown`
- **THEN** the orchestrator adjudicates it from the diff and evidence and does not
  dispatch a fix on the unknown value

### Requirement: Post-archive findings are carried forward, not reopened

A defect, risk, or missing verification discovered after a change is archived
SHALL be recorded as a carry-forward item in the run ledger. The record SHALL
include the originating archived change, the current change, the locus
(`path[:symbol]`), observed and required behavior, evidence, impact, and
whether the item affects a later planned change.

#### Scenario: A defect in change one is found while starting change two
- **WHEN** change two’s tests reveal a defect in change one’s archived
  implementation
- **THEN** the orchestrator records a carry-forward item and continues change two
  without reopening change one

#### Scenario: An archived delta is not edited
- **WHEN** a later fix changes behavior that an archived change introduced
- **THEN** the archived delta and archive directory remain byte-identical

### Requirement: Human gates are resolved and enforced

The orchestrator SHALL resolve the human-gate set in this order: an explicit
`HUMAN_GATES` invocation value; then the plan frontmatter's `human_gates` list
when a plan is named; then the empty list. An explicit value SHALL replace the
frontmatter list rather than add to it, and an explicit `HUMAN_GATES: none`
SHALL clear the plan's gates for that run and be recorded verbatim.

#### Scenario: Plan frontmatter declares the gate
- **WHEN** the plan declares `human_gates: [add-container-admin-role]` and the
  invocation supplies no override
- **THEN** the orchestrator drives the preceding changes and stops before
  `add-container-admin-role`

#### Scenario: Explicit input overrides the plan
- **WHEN** the plan lists a gate but the operator supplies a different
  `HUMAN_GATES` value
- **THEN** the explicit value is authoritative and the plan list is not merged
  into it

#### Scenario: Unknown gate slug fails preflight
- **WHEN** a resolved gate names a change that is not in the plan
- **THEN** the orchestrator stops before dispatching any worker and reports the
  unknown slug

#### Scenario: Standalone gate names the selected change
- **WHEN** a no-plan standalone run selects `add-container-admin-role` through
  `START_CHANGE` and the operator supplies
  `HUMAN_GATES: add-container-admin-role`
- **THEN** the orchestrator validates the gate against that one owned slug and
  stops before dispatching any worker, naming the gate and the resume
  instruction

#### Scenario: Standalone gate on any other slug fails preflight
- **WHEN** a no-plan standalone run is the sole owned slug `add-container-admin-role`
  and `HUMAN_GATES` names a different change or two changes
- **THEN** the orchestrator fails closed before dispatch and reports the
  unmatched slug rather than treating the gate as cleared or falling back to
  another change

### Requirement: Bookkeeping is bounded and six fields per row

The orchestrator SHALL record six fields for each ledger row: `change`,
`stage`, `dispatch`, `gate result`, `evidence path`, and `next action`, with
prose for a decision and its basis. It SHALL NOT duplicate a second mandatory
record schema, a mandatory array, or a reviewer-returned array such as
`coverage[]`: the reviewer's report remains the single coverage record,
referenced by path and verdict, never copied or re-stated in the ledger or the
final report.

#### Scenario: A record-only update needs no writer
- **WHEN** a stage produces only record-only updates on top of the stage reply
- **THEN** the orchestrator records the six-field rows in the reply and
  dispatches no ledger writer

#### Scenario: A no-change stage needs no write
- **WHEN** a stage completes with no decision change and no new evidence
- **THEN** the orchestrator records nothing beyond the stage reply and
  dispatches no writer

#### Scenario: Evidence packet uses git identity
- **WHEN** an accepted source path is in the repository
- **THEN** the packet names its git object at `HEAD` rather than a copied hash

### Requirement: Operator statements are quoted once

An operator statement is an explicit statement in the invocation, a dispatch
reply, or a recorded message. When it affects a decision, the orchestrator and
auditor SHALL quote it once and use it for the subject it names. There SHALL
be no attestation schema and no mandatory attestation record shape.

#### Scenario: Authority statement authorizes the named commit
- **WHEN** the operator authorizes committing the accepted source baseline
- **THEN** the hygiene writer records the statement once and commits the named
  pathspecs without asking again

#### Scenario: Statement cannot waive a hard content check
- **WHEN** the operator states that the source is at `HEAD` but the accepted path
  is missing at `HEAD`
- **THEN** the auditor still reports the content check as failed

### Requirement: A liveness check does not interrupt a live child

An idle session marker is an observation, not an interruption. While the
ledger records the stage in flight and a live child session exists for it, and
the child has produced progress more recently than the marker, or the marker
is contradicted by the child's in-flight state, the orchestrator SHALL
continue waiting.

#### Scenario: Idle marker with a live child waits
- **WHEN** a status report says a session is idle while the ledger records the
  stage in flight and the child is still producing progress
- **THEN** the orchestrator records no stale-idle marker, does not cancel or
  re-dispatch, and continues waiting

#### Scenario: A missing child is reconciled before re-dispatch
- **WHEN** no live child exists, no terminal result is available, and the ledger
  says the stage is in flight
- **THEN** the orchestrator reconciles once from the ledger and only then
  re-dispatches

### Requirement: Controller specs set the floor and a plan may only tighten them

A controller capability spec SHALL set the floor for a plan-level run. Where
an accepted plan's own text and a controller spec prescribe different behavior
for the same situation, the tighter rule SHALL govern. A plan SHALL NOT loosen
a controller policy, safety floor, gate, acceptance tier, scope, stop
condition, or hard handoff check, and a provision that would loosen the floor
SHALL be void for that run and recorded as plan drift.

#### Scenario: A plan’s lowered gate is void
- **WHEN** plan prose removes a mandatory gate
- **THEN** the provision is void, the orchestrator records it as plan drift, and
  the controller rule governs

#### Scenario: Plan silence does not relax the controller rule
- **WHEN** a plan says nothing about the safety floor
- **THEN** the controller floor applies unchanged

## ADDED Requirements

### Requirement: A proper-subset shrink continues only with closure evidence

A blocking set that is a proper subset of the previous one, with closure
evidence, SHALL continue with another scoped fix: every current blocker
identity was in the previous set, the previous set had at least one identity
the current set no longer has, and the evidence names how each closed identity
was proved closed.

#### Scenario: A shrink without named closure evidence does not continue
- **WHEN** the new blocking set is a proper subset of the previous one and the evidence
names only some of the closed identities
- **THEN** that shrink alone does not earn another scoped fix

### Requirement: A non-shrinking or reshaped blocker stops the run

**No shrink, a new blocker, a renamed blocker, a split blocker, or a
downgraded blocker** SHALL stop the run, which SHALL report the residual
blockers, their evidence, and the operator options. A round that is no longer
acceptable SHALL stop rather than widen scope.

#### Scenario: A round that would widen scope stops instead
- **WHEN** the current fix round is no longer acceptable
- **THEN** the orchestrator stops rather than widen the change’s scope

### Requirement: More fix rounds need an authorization recorded once per change

An operator MAY explicitly authorize more fix rounds for one change. The
authorization SHALL be per change, recorded once, and never inherited by a
different change.

#### Scenario: An authorization does not carry to another change
- **WHEN** one change carries a recorded authorization for more fix rounds and the next
change has none
- **THEN** the next change gets no additional round

### Requirement: No cap override, numeric cap, unchanged-diff rule, or inherited budget exists

There SHALL be no `cap_override`, no numeric review or dispatch cap, no
unchanged-diff rule, and no corrective-budget inheritance; a clean node's
six-dispatch / two-cycle profile SHALL be reported as an observation, never as
a gate.

#### Scenario: A clean node’s dispatch profile is never a gate
- **WHEN** a run reaches the six-dispatch / two-cycle profile of a clean node
- **THEN** the profile is reported as an observation and no cap stops the run

### Requirement: Only a genuine wall-clock limit stops the run

The only runaway guard SHALL be a genuine wall-clock limit — the optional
`BUDGET` value, or a plan budget when it names one. When that limit is
exceeded, the run SHALL stop and report the residual work and the operator
options.

#### Scenario: An exhausted wall-clock budget stops the run
- **WHEN** the optional `BUDGET` value or a plan budget is exceeded
- **THEN** the run stops and reports the residual work and the operator options

### Requirement: The classification is derived from two reviewer-supplied fields

The reviewer SHALL supply `introduced_by_diff` (`yes|no|unknown`) and
`adjacent_scope` (`true|false`) on every finding. The orchestrator SHALL
derive the classification with this precedence: `adjacent_scope: true` →
`adjacent_scope`; else `introduced_by_diff: yes` → `introduced_by_diff`; else
`pre_existing`.

#### Scenario: The precedence resolves a finding marked both ways
- **WHEN** a finding carries `adjacent_scope: true` and `introduced_by_diff: yes`
- **THEN** it is classified `adjacent_scope`

### Requirement: An unknown classification is resolved before a fix

`unknown` SHALL NOT earn a fix. The orchestrator SHALL resolve it from the
diff, the accepted scope, and the evidence first, and SHALL record the
resulting classification and its basis.

#### Scenario: A resolved unknown is recorded with its basis
- **WHEN** the orchestrator adjudicates an `unknown` value to `pre_existing`
- **THEN** it records that classification and the basis it used

### Requirement: Each classification has one disposition

Only a blocking `introduced_by_diff` finding SHALL earn a scoped fix.
`adjacent_scope` findings SHALL be recorded as a new slice or follow-up and
SHALL NOT be fixed in the current change or block it. `pre_existing` findings
SHALL be recorded as carry-forward items and SHALL NOT reopen an archived
change.

#### Scenario: Only a blocking introduced finding earns the fix
- **WHEN** a review returns one blocking `introduced_by_diff` finding and one
`adjacent_scope` finding
- **THEN** only the introduced finding earns a scoped fix and the adjacent one becomes a
follow-up

### Requirement: A carry-forward item never reopens the archived change

The orchestrator SHALL NOT reopen the archived change, edit its archived
delta, re-run its review as if it were active, or insert an unplanned
follow-up change into the plan. If the item makes a later change's dependency
or accepted behavior impossible, that later change blocks or fails on its own
acceptance criteria.

#### Scenario: A carry-forward item inserts no unplanned change
- **WHEN** a carry-forward item would need work beyond the current change
- **THEN** no unplanned follow-up change is inserted into the plan

### Requirement: A resolved gate is validated against the run’s owned slugs

Every resolved entry SHALL be validated against the change slugs the run owns:
the plan's exact change slugs in a named-plan run, and in a no-plan standalone
run (`START_CHANGE`, or `CHANGE` with no `PLAN`) the one already-authored slug
the run selected.

#### Scenario: An explicit gate is validated against the plan’s own slugs
- **WHEN** the operator supplies `HUMAN_GATES: <slug>` and the plan owns that exact slug
- **THEN** the entry validates against the plan’s exact change slugs

### Requirement: An unmatched gate slug is a fail-closed preflight error

A resolved entry that is not an exact owned slug SHALL be a fail-closed
preflight error: the orchestrator SHALL stop before dispatching any worker and
report the unmatched slug. In a standalone run, an entry naming any other slug
— including a second slug — SHALL fail closed the same way.

#### Scenario: A mixed gate set stops on its unmatched entry
- **WHEN** a run resolves one owned gate entry and one unmatched entry
- **THEN** the preflight stops before any worker dispatch and reports the unmatched slug

### Requirement: A gated change is not worked and its dependents wait

A change in the resolved human-gate set SHALL be operator-gated: the
orchestrator SHALL NOT author, implement, review, archive, or dispatch any
work for it, and SHALL stop before starting it, reporting the gate and the
resume instruction. A later change that depends on a gated change SHALL NOT
start until the gate is cleared and the dependency is complete.

#### Scenario: A gated change receives no authoring or archive
- **WHEN** the plan’s next change is in the resolved gate set
- **THEN** no authoring, implementation, review, or archive is dispatched for it, and the
gate and resume instruction are reported

### Requirement: A gate is never bypassed and no plan or tier lowers it

The orchestrator SHALL NOT infer a gate bypass, read an unmatched gate as
cleared, fall back to another plan or change, or silently drop a resolved
entry to keep moving. Human gates are protected: no plan, tier, split, or
operator convenience lowers them.

#### Scenario: Plan prose does not lower a human gate
- **WHEN** plan prose says to proceed past a declared gate
- **THEN** the gate stands and no bypass is inferred

### Requirement: The six-field row is written in the stage reply

The six-field row SHALL be recorded in the stage reply itself. The
orchestrator SHALL NOT dispatch a ledger writer, including for a record-only
update, and SHALL NOT batch record-only events into a separate write. A stage
with no decision change and no new evidence SHALL need no separate write at
all.

#### Scenario: Record-only updates are never batched
- **WHEN** two record-only updates occur in one stage
- **THEN** neither is batched into a separate write

### Requirement: The evidence packet carries git identity, not a bare hash

The evidence packet SHALL carry paths, git object/`HEAD` identities, commands,
exit codes, and counts, plus each claim's status and classification. A hash
SHALL appear only where the proof is out of git or crosses hosts.

#### Scenario: Out-of-git proof is the only place a hash appears
- **WHEN** the accepted artifact lives outside the repository
- **THEN** the packet carries a hash for it, and an in-repository path carries its git
object at `HEAD` instead

### Requirement: An operator statement converts no repository fact and widens no scope

An operator statement SHALL NOT make a false repository claim true, SHALL NOT
substitute for a hard content check the auditor can read from `HEAD`, and
SHALL NOT widen the change's accepted scope. When it conflicts with a hard
repository fact, the orchestrator SHALL record the conflict and stop for a
human-only decision.

#### Scenario: A conflicting statement stops for a human-only decision
- **WHEN** an operator statement conflicts with a hard repository fact
- **THEN** the orchestrator records the conflict and stops for a human-only decision

### Requirement: A live child’s stage is never logged as stale or re-dispatched

The orchestrator SHALL NOT log a stale-idle marker as a ledger record or a
stage event, and SHALL NOT re-dispatch the stage, cancel the child, open a
duplicate session, or start the next stage.

#### Scenario: A live child’s stage is not cancelled or duplicated
- **WHEN** the ledger records a stage in flight and a live child session exists for it
- **THEN** the orchestrator opens no duplicate session, starts no next stage, and records
no stale-idle event

### Requirement: A stage is interrupted only on a confirmed absence

A stage is interrupted only when no live child exists, no terminal result is
available, the ledger records it in flight, and the absence is confirmed by
the harness or the operator. The orchestrator SHALL reconcile once from the
ledger before re-dispatching.

#### Scenario: A confirmed absent child is reconciled before re-dispatch
- **WHEN** no live child exists, no terminal result is available, the ledger records the
stage in flight, and the harness confirms the absence
- **THEN** the orchestrator reconciles once from the ledger before re-dispatching

### Requirement: A plan may tighten the floor and plan silence changes nothing

An accepted plan MAY tighten the floor by adding a gate, narrowing a change's
scope, or raising an evidence bar. Plan silence SHALL leave the controller
rule unchanged.

#### Scenario: A tightened plan leaves the rest of the floor unchanged
- **WHEN** a plan adds a gate and raises an evidence bar
- **THEN** the tighter rule governs and the remaining controller floor applies unchanged
