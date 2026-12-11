# plan-handoff-gate Specification

## Purpose

Define the mandatory transition between changes in a plan-level
`opsx-orchestrator` run. A change is not complete merely because it is archived;
the repository must be reproducible from `HEAD` and safe for the next change, or
the run must stop and repair the handoff. `poc` and `phase` verify the handoff
from the archiver's clean-`HEAD` record; only `release` dispatches a fresh
integration audit. The contract covers the named-plan run and the approved
model-level standalone change driven by a configured `opsx-orchestrator`
invocation with `START_CHANGE` (or `CHANGE` with no plan); it does not cover the
deterministic `opsx-plan` / `opsx-run` runtime or the legacy `/opsx-ship`
conductor.

## Requirements

### Requirement: A change is not complete until the handoff is verified

The plan-level orchestrator SHALL verify the handoff after each change is
archived and before dispatching any work for the next change.

It SHALL not mark the change complete or start the next change until the
handoff is ready.

The orchestrator SHALL include the verified handoff result in the run ledger
and the final report, and SHALL NOT report “no open blockers” while the
handoff is not ready.

#### Scenario: Archived change with an uncommitted implementation does not advance
- **WHEN** a change is archived but its accepted implementation files exist only
  in the working tree
- **THEN** the handoff is not ready, the orchestrator records the blocker, and it
  dispatches no work for the next change

#### Scenario: Handoff-ready change advances
- **WHEN** the implementation, plan (when named), evidence, and next-phase
  prerequisites are reproducible from `HEAD` and the handoff is verified
- **THEN** the orchestrator records the verified result and may select the next
  change

### Requirement: The contract covers the approved model-level standalone route

This handoff contract SHALL apply to both forms of the approved model-level
path: a named plan, and a standalone change driven by a configured
`opsx-orchestrator` invocation with `START_CHANGE: <change-id>`, or `CHANGE:
<change-id>` with no plan. A standalone change SHALL run the same stages and
the same handoff, with no compiled manifest, no mandatory split, and no
plan-at-`HEAD` requirement.

#### Scenario: A standalone change uses the same handoff
- **WHEN** `opsx-orchestrator` is invoked with `START_CHANGE` and no plan
- **THEN** it drives the same stages and handoff, and `plan-at-head` passes because
  no plan was named

#### Scenario: Acceptance resolves node, then invocation, then plan, then poc
- **WHEN** a node declares `**Acceptance:** phase`, the invocation supplies no
  tier, and the plan records `acceptance: release`
- **THEN** `phase` governs the node and the mandatory gates at that tier still
  apply

#### Scenario: A lower tier never removes a mandatory gate
- **WHEN** a node override or invocation value resolves to `poc`
- **THEN** mandatory and human gates still apply unchanged

#### Scenario: No retired route is offered as the standalone path
- **WHEN** the contract is read for how to run one already-authored change
- **THEN** it names the configured `opsx-orchestrator` invocation only, and offers
  no deterministic executable or legacy conductor as an alternative

### Requirement: `poc` and `phase` use the archiver clean-HEAD record

At `poc` and `phase` there SHALL be no separate verification-only dispatch:
the handoff is the archiver's clean-`HEAD` record plus the orchestrator's
verification of the exact revision, and the archiver that made the archive
commit SHALL return that record.

#### Scenario: Empty implementation record blocks
- **WHEN** accepted source differs from the archive parent and the archiver
  returns an empty `implementation_paths`
- **THEN** the handoff is not ready and the orchestrator stops before the next
  change

#### Scenario: Committed ancestor is accepted
- **WHEN** the accepted source was committed in an ancestor and final `HEAD`
  contains the reviewed tree entries and lineage
- **THEN** the handoff passes without an amend or re-commit, and the accepted
  paths are still listed and proved

#### Scenario: A path whose content changed blocks
- **WHEN** an accepted path exists at final `HEAD` but its mode, type, or blob
  differs from the accepted per-path proof
- **THEN** the handoff is not ready even though the path exists and the accepted
  revision is an ancestor

#### Scenario: A frozen uncommitted candidate is accepted without a pre-commit
- **WHEN** the review accepted a frozen candidate through recorded per-path blob
  ids and a diff identity at `BASE`, and final `HEAD` reproduces those entries
- **THEN** the handoff passes without demanding a pre-commit

#### Scenario: A different revision or content is rejected
- **WHEN** final `HEAD` reproduces a different revision or a different blob for
  an accepted path
- **THEN** the handoff is not ready

#### Scenario: An unclean tracked tree at verified HEAD blocks
- **WHEN** the tracked worktree has a modification not explicitly allowed at the
  verified final `HEAD`
- **THEN** the clean-`HEAD` record is not proved and the handoff is not ready

#### Scenario: Artifacts-only change is expressly scoped
- **WHEN** a change genuinely has no source and the orchestrator expressly
  scoped it as artifacts-only
- **THEN** an empty implementation set is allowed and the archive is valid

### Requirement: `release` uses a fresh independent audit

At `release` the orchestrator SHALL dispatch a fresh, read-only
`opsx-integration-auditor` after archive. The auditor SHALL be a different
session from the change writer, implementer, reviewer, and archiver, SHALL not
be spawned by them, and SHALL not edit, stage, commit, push, or archive.

#### Scenario: Auditor is fresh and independent
- **WHEN** the orchestrator dispatches the release audit after archive
- **THEN** the auditor is a different session from the writer, implementer,
  reviewer, and archiver

#### Scenario: Report has exactly four keys
- **WHEN** an audit completes
- **THEN** its JSON has `status`, `checks`, `blockers`, and `next_action`, and
  `status` is ready exactly when the checks support it

#### Scenario: Nine checks and no perf check
- **WHEN** an audit runs
- **THEN** it reports the nine named checks and never a `perf-script-from-head`
  check

### Requirement: The handoff verifies a reproducible HEAD

The handoff SHALL verify that the tracked worktree is clean except for
explicitly allowed user-owned or ignored paths.

#### Scenario: An unauthored next change is still handoff-ready
- **WHEN** the next change has no `proposal.md` at `HEAD` because its authoring
  stage has not run, and every other handoff check passes
- **THEN** the audit reports ready and does not create a next-change intake
  blocker

#### Scenario: The planned next change is already active
- **WHEN** the active directory at the next change's planned slug declares that
  same next change
- **THEN** the readiness check passes and no mutation or new start is required

#### Scenario: Local branch without an upstream is handoff-ready
- **WHEN** the branch is committed and no remote upstream exists, and the
  remaining handoff checks pass
- **THEN** the audit reports ready and does not request a no-push waiver

#### Scenario: A plan-level dispatch omitting PLAN_PATH blocks
- **WHEN** the orchestrator dispatches the archiver for a plan-level change
  without `PLAN_PATH`
- **THEN** the archiver returns blocked and never treats the omission as a
  standalone run

#### Scenario: Explicit PLAN_PATH none is standalone
- **WHEN** the orchestrator passes exactly `PLAN_PATH: none` and
  `ACCEPTED_PLAN: none`
- **THEN** the clean-`HEAD` record carries `plan: none`, the plan-at-`HEAD`
  requirement does not apply, and no other plan is substituted

#### Scenario: A named plan missing at HEAD blocks
- **WHEN** the run names a plan but the plan does not exist at final `HEAD`
- **THEN** the handoff is not ready and the orchestrator does not fall back to a
  different plan

#### Scenario: A named plan's content differs at HEAD
- **WHEN** the named plan exists at final `HEAD` but its mode, type, or blob
  differs from the accepted plan proof
- **THEN** the handoff is not ready and the blocker names both tree entries

#### Scenario: A standalone run has no plan-at-HEAD requirement
- **WHEN** no plan is named and the run drives a standalone change
- **THEN** `plan-at-head` passes with the reason that no plan was named

#### Scenario: Source content and lineage verify at HEAD
- **WHEN** every accepted source path exists at `HEAD` with the accepted content
  and the accepted revision is an ancestor
- **THEN** the source-reproducibility check passes

#### Scenario: Dead evidence paths are unqualified
- **WHEN** a committed evidence manifest references a path that no longer exists
  at `HEAD` and the artifact is not the sole basis of an accepted claim
- **THEN** the audit reports the evidence as unqualified with a carry-forward
  record rather than passed

### Requirement: Evidence manifests are read from HEAD

The evidence manifest SHALL be read from `HEAD`, never from the worktree. A
committed manifest whose worktree copy is missing SHALL still be read from
`HEAD`. A manifest that exists only in the worktree SHALL be reported as
blocked with a scoped repair to commit it, never as a pass.

#### Scenario: An unreadable manifest fails without crashing
- **WHEN** a committed manifest exists but cannot be read or parsed
- **THEN** the evidence check is failed with a scoped repair and the report is
  still returned

#### Scenario: A worktree-only manifest is blocked
- **WHEN** an evidence manifest exists in the worktree but is not committed at
  `HEAD`
- **THEN** the evidence check fails with a scoped repair to commit the manifest

#### Scenario: No manifest at all passes
- **WHEN** the repository has no committed evidence manifest
- **THEN** the evidence check passes with that statement as its evidence

### Requirement: Handoff repair is scoped and re-audited at release

When the release audit returns blockers, the orchestrator SHALL split them by
`repair.owner` and dispatch `opsx-repo-hygiene` only with the repository
repairs whose owner is `opsx-repo-hygiene`. A plan-reachable
`resolve-slug-collision` blocker SHALL be resolved at plan level by the
orchestrator, which SHALL NOT start or author the colliding change and SHALL
make no repository mutation. An out-of-plan occupant SHALL be an
`operator-decision` stop.

#### Scenario: Baseline commits while evidence remains blocked
- **WHEN** the blocker list contains accepted source files plus an unresolved
  evidence question
- **THEN** the hygiene writer commits the source baseline and plan first, and
  reports the evidence question as the remaining blocker

#### Scenario: A missing artifact is not claimed verified
- **WHEN** an original evidence artifact no longer exists anywhere the writer can
  read
- **THEN** the writer records it as unqualified and asserts no verification

#### Scenario: The writer refuses to invent scope
- **WHEN** the accepted implementation set cannot be named
- **THEN** the hygiene writer returns `blocked` instead of committing the whole
  worktree

### Requirement: Archive-only completion blocks the next change

An archive commit whose implementation-path set is zero, while accepted source
remains outside `HEAD`, SHALL not be handoff-ready: the orchestrator SHALL
treat the run as archived but not delivered and SHALL stop before the next
change.

#### Scenario: Operator restricts the archive to archive/spec paths
- **WHEN** the operator authorizes an archive-only commit and implementation
  source remains uncommitted
- **THEN** the orchestrator records the waiver, reports the handoff as not ready,
  and does not start the next change

#### Scenario: Artifacts-only archive is valid
- **WHEN** a change genuinely has no source and the orchestrator expressly
  scoped it as artifacts-only
- **THEN** the archive is valid and the handoff does not treat the empty set as a
  failure

### Requirement: Orchestrator-owned changes continue autonomously

The plan-level orchestrator SHALL drive every change that is not in the
resolved human-gate set end-to-end without asking the operator for internal
repository, evidence, commit, or intake decisions. It SHALL NOT ask a question
whose answer is already determined by the plan, the change artifacts, the
audit, or the acceptance tier.

#### Scenario: Internal repair does not become a question
- **WHEN** a handoff check finds uncommitted source and an ignored-run-state gap
- **THEN** the orchestrator dispatches the scoped repair and continues without
  asking the operator to choose commit or evidence policy

#### Scenario: Changes one through three need no internal intake
- **WHEN** a plan declares one human gate on its fourth change
- **THEN** the orchestrator authors, implements, reviews, archives, and hands
  off changes one through three without requesting an internal intake decision

### Requirement: Commits and amendments are local to the run

The orchestrator SHALL exercise commit authority through its archiver and
hygiene workers, and SHALL ensure local commits contain the accepted archive
scope and the handoff repairs. The orchestrator and its workers SHALL NOT
push, create a remote branch, open a pull request, merge a pull request, or
require a remote upstream.

#### Scenario: Local commit needs no upstream
- **WHEN** the archive commit and handoff repair are complete on a local branch
  with no remote
- **THEN** the run is delivered locally and no push or pull request is attempted

#### Scenario: The orchestrator does not amend another worker’s commit
- **WHEN** a correction belongs to a commit created by a different worker or an
  earlier change
- **THEN** the orchestrator creates a new local commit instead of amending it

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

### Requirement: Usage accounting is optional

The run SHALL report observed tokens and cost, or state that usage was
`not reported`. It SHALL NOT require per-stage usage accounting and SHALL NOT pad
a missing measurement with a bare `$0` or `$0.00`.

#### Scenario: Missing usage is reported as not reported
- **WHEN** neither the harness nor the child reports token usage
- **THEN** the run says usage was `not reported`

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

### Requirement: Handoff evidence is proportional

The handoff SHALL keep the nine reproducibility checks. Evidence already recorded
in the ledger SHALL be reused by reading the path and git identity at `HEAD`
instead of re-collecting a duplicate transcript. The auditor and hygiene writer
SHALL return the minimal fields that prove their checks.

An operator statement SHALL NOT waive a hard content check the auditor can read
from `HEAD`; `source-manifest-at-head`, `plan-at-head`, and
`archive-commit-implementation-paths` remain machine-verified.

#### Scenario: Recorded evidence is reused
- **WHEN** the ledger records an accepted source path and its git identity
- **THEN** the auditor reads that path at `HEAD` and does not require a duplicate
  transcript

#### Scenario: A hard content check still runs
- **WHEN** the operator states that the source is committed but
  `source-manifest-at-head` is unverified
- **THEN** the auditor still verifies the accepted paths at `HEAD`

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

### Requirement: The model-level orchestrator is the contract’s only execution authority

The model-level orchestrator SHALL be the only execution authority this
contract names. This contract SHALL NOT refer to a deterministic runtime or a
separate conductor as an alternative route: `opsx-plan`, `opsx-run`,
`opsx-watch-plan`, and `/opsx-ship` are deleted, and no requirement SHALL ask
for one of them in place of the orchestrator.

#### Scenario: A deleted executable is not execution authority
- **WHEN** a contract or requirement text names a deleted deterministic or conductor
  executable as the route for one change
- **THEN** the contract treats that route as deleted and names the model-level
  `opsx-orchestrator` as the only authority

### Requirement: The effective acceptance tier resolves node, invocation, plan, then `poc`

The effective acceptance tier SHALL resolve as the selected node’s
`**Acceptance:**` override, then the explicit invocation value, then the plan
frontmatter’s `acceptance` value, then the default `poc`. A plan acceptance
defaulting to `poc` SHALL NOT remove a mandatory gate, and no node override,
invocation value, plan, tier, split, or operator convenience SHALL lower a
mandatory or human gate.

#### Scenario: Resolution falls through to the plan value
- **WHEN** a node declares no `**Acceptance:**`, the invocation supplies no tier, and the
  plan frontmatter records `acceptance: phase`
- **THEN** `phase` governs that node and the mandatory gates at that tier still apply

### Requirement: The implementation set is explicit and proved per path

The clean-`HEAD` record SHALL carry the explicit, non-empty
`implementation_paths` set the archive carried, and for each accepted
implementation path the accepted tree entry — path, mode, type, and blob
identity, or intentional deletion — compared with the same path at final
`HEAD`.

#### Scenario: The record proves each accepted path against final HEAD
- **WHEN** the archiver returns the record for a change with accepted implementation
  paths
- **THEN** each accepted path carries its accepted tree entry — path, mode, type, and
  blob identity, or an intentional deletion — compared with the same path at
  final `HEAD`

### Requirement: The implementation-path proof fails closed on a source defect

The implementation-path proof SHALL fail closed on an omitted or empty set
while accepted source differs from the archive parent, on a path missing at
final `HEAD`, uncommitted, or differing in mode, type, or blob, on an
unrecorded intentional deletion, and on an archive naming only artifact paths
— the change directory and synced `openspec/specs/` files — without an
explicit source record, unless the change is genuinely artifacts-only and
expressly scoped as such.

#### Scenario: An artifact-paths-only archive without a source record blocks
- **WHEN** the archive names only the change directory and synced `openspec/specs/` files
  while accepted source differs from the archive parent
- **THEN** the record fails closed unless the change is genuinely artifacts-only and
  expressly scoped

### Requirement: The archiver dispatch passes an explicit `PLAN_PATH` and `ACCEPTED_PLAN`

The plan-level archiver dispatch SHALL pass an explicit `PLAN_PATH` naming the
accepted plan, or exactly `PLAN_PATH: none` for a genuinely standalone run,
together with `ACCEPTED_PLAN` carrying the accepted plan tree entry or `none`.
Omitting `PLAN_PATH` SHALL block, and an absent field SHALL NOT be treated as
standalone. The release auditor SHALL receive the same explicit `PLAN_PATH`
and `ACCEPTED_PLAN` inputs.

#### Scenario: The auditor receives the same plan inputs as the archiver
- **WHEN** the orchestrator dispatches the release auditor for a named plan
- **THEN** the dispatch carries the same explicit `PLAN_PATH` and `ACCEPTED_PLAN` the
  archiver received

### Requirement: The plan proof records and compares the accepted plan entry at `HEAD`

The clean-`HEAD` record SHALL carry the plan proof: the explicit `PLAN_PATH`
received, and, when a plan is named, its accepted tree entry — path, mode,
type, and blob identity — compared by the archiver and by the auditor with
`git ls-tree HEAD -- <PLAN_PATH>`; a different blob is a content change, not a
pass. A named plan absent at final `HEAD`, differing from `ACCEPTED_PLAN` or
from the accepted entry, or carrying no accepted entry SHALL block.

#### Scenario: A named plan with no accepted entry blocks
- **WHEN** a plan is named and the accepted plan entry is missing from the proof
- **THEN** the handoff is not ready and the missing entry is the reported blocker

### Requirement: The orchestrator verifies the returned proof, not a claim

The orchestrator SHALL verify the exact revision and the per-path content from
the archiver’s returned proof, not from a claim, a path’s mere existence, or
ancestry. The accepted per-path proof SHALL be the reviewer’s, derived from
the actual reviewed artifacts, and it SHALL be bound to an immutable reviewed
revision, tree, or diff identity.

#### Scenario: A claim or a path’s existence is not proof
- **WHEN** each accepted path exists at final `HEAD` but the archiver returns no per-path
  proof
- **THEN** the orchestrator does not verify the handoff and records the missing proof

### Requirement: Ancestor-committed source is accepted without a re-commit

Already-committed accepted source in an ancestor commit SHALL be allowed
without an amend or a re-commit: the requirement is that final `HEAD` contains
the reviewed tree entries and lineage, not that one particular commit object
holds the bytes, and the accepted paths SHALL still be listed and proved.

#### Scenario: Ancestor-committed source is still listed and proved
- **WHEN** the accepted source was committed in an ancestor commit and the archive
  carried no source of its own
- **THEN** the record still lists and proves each accepted path without an amend or
  re-commit

### Requirement: A frozen uncommitted candidate is accepted through its snapshot identity

A frozen uncommitted candidate SHALL be accepted through a reproducible
per-path snapshot identity — recorded blob ids plus a diff identity at `BASE`,
or a tree object — without requiring a pre-commit, and any different revision
or content SHALL be rejected.

#### Scenario: A snapshot identity that does not reproduce is rejected
- **WHEN** a frozen candidate carries recorded blob ids but no diff identity at `BASE`
  and no tree object
- **THEN** the record does not accept it, because the per-path snapshot identity does not
  reproduce

### Requirement: The record is measured at one verified final `HEAD`

The clean-`HEAD` record SHALL carry the final `HEAD` and the immutable
accepted revision, tree, or `BASE_REV + DIFF_ID` identity, the tracked
worktree status measured at that same verified final `HEAD`, and the archive
commit and its identity. It SHALL fail closed when the tracked worktree is not
clean at that `HEAD` apart from explicitly allowed paths, and when a commit
accepted revision is not in the final `HEAD` lineage.

#### Scenario: The record’s proof and worktree status name one HEAD
- **WHEN** the record reports the accepted identity and the tracked worktree status
- **THEN** both are measured at the same verified final `HEAD`, and a status measured
  elsewhere is not proof

### Requirement: The release auditor reads the accepted source and evidence at `HEAD`

The auditor SHALL independently read the accepted source, the plan when one is
named, the archive lineage, and the qualification evidence at `HEAD`. The
dispatch SHALL pass the same explicit `PLAN_PATH` and `ACCEPTED_PLAN` as the
archiver; an omitted `PLAN_PATH` SHALL block, and an explicit `PLAN_PATH:
none` SHALL be the only standalone form.

#### Scenario: The auditor reads the accepted source and evidence itself
- **WHEN** the release audit runs
- **THEN** the auditor reads the accepted source, the named plan, the archive lineage,
  and the qualification evidence at `HEAD` rather than a summary

### Requirement: The release audit reports exactly nine named checks

The auditor SHALL verify exactly nine checks: `tracked-tree-clean`;
`source-manifest-at-head`; `plan-at-head`, not applicable when no plan is
named; `archive-commit-implementation-paths`; `run-state-ignored`;
`evidence-at-head`; `next-change-readiness`; `local-only-delivery`; and
`fresh-checkout-checks`.

#### Scenario: Each check carries its own evidence at HEAD
- **WHEN** an audit completes
- **THEN** each of the nine named checks reports its own evidence bound to the verified
  `HEAD`

### Requirement: The audit report has exactly four keys and no shadow verdict

The auditor SHALL return exactly four top-level keys: `status`, `checks`,
`blockers`, and `next_action`. `status` SHALL be derived from the checks and
bound to the verified `HEAD` in each check’s own evidence; there SHALL be no
separate verdict field and no shadow verdict.

#### Scenario: The report’s status is derived from the checks
- **WHEN** every check passes
- **THEN** `status` is ready because the checks support it, and no separate verdict field
  restates it

### Requirement: The release proof is per path and by content

The release proof SHALL be per path and by content: each accepted source path
and the named plan SHALL be compared to `HEAD` by tree entry — mode, type, and
blob object id, or a recorded intentional deletion — and the tracked worktree
status SHALL be measured at that same verified `HEAD`. A path that exists at
`HEAD` with a different blob is a content change, not a pass, and ancestry
alone never proves content.

#### Scenario: A different blob is a content change, not a pass
- **WHEN** an accepted path exists at `HEAD` with a different blob object id
- **THEN** the release proof reports a content change rather than a pass

### Requirement: Qualification evidence is bound through the committed manifest

Required release-qualification artifacts SHALL be bound through the committed
evidence manifest so the `evidence-at-head` check proves them at `HEAD`; a
qualification claim with no manifest entry that resolves at `HEAD` is
unqualified, never passed.

#### Scenario: A qualification claim with no manifest entry is unqualified
- **WHEN** a required release-qualification artifact has no committed manifest entry that
  resolves at `HEAD`
- **THEN** the claim is recorded as unqualified and never as passed

### Requirement: A post-archive content mismatch is a freeze violation, not a repair

A content mismatch SHALL NOT be routed to a repair writer as a commit. It is a
post-archive freeze violation reported with the accepted and observed object
ids, not a handoff repair, and only a new reviewed change may address it.

#### Scenario: A freeze violation is not repaired by a repair commit
- **WHEN** the release audit finds a post-archive content mismatch
- **THEN** the orchestrator reports the accepted and observed object ids and routes no
  repair commit, and only a new reviewed change may address it

### Requirement: The `source-manifest-at-head` check proves each accepted path at `HEAD`

The handoff SHALL verify that every accepted implementation path is present at
`HEAD` with the accepted per-path tree entry — mode, type, and blob object id,
or a recorded intentional deletion — and, when the accepted identity is a
commit, that the accepted revision is in `HEAD`’s lineage; path existence or
ancestry alone is never proof.

#### Scenario: An uncommitted accepted path fails the source check
- **WHEN** an accepted implementation path exists only in the worktree at final `HEAD`
- **THEN** the `source-manifest-at-head` check fails

### Requirement: The `plan-at-head` check proves the named plan at `HEAD`

The handoff SHALL verify that the plan the next change will read is present at
`HEAD` with the accepted plan tree entry when a plan is named, and a named
plan absent from final `HEAD` or carrying a different mode, type, or blob
SHALL block; a standalone run has no plan-at-`HEAD` requirement and SHALL
never fall back to a different plan.

#### Scenario: A standalone run does not adopt another plan
- **WHEN** no plan is named and a plan exists at `HEAD`
- **THEN** no plan is substituted, `plan-at-head` does not apply, and the handoff does
  not read that plan

### Requirement: The `archive-commit-implementation-paths` check proves the source record

The handoff SHALL verify that the archive lineage contains the explicit
accepted implementation paths, or that a genuine artifacts-only change is
expressly scoped with no source.

#### Scenario: The archive scope check reads the archive commit
- **WHEN** the archive commit carries the explicit accepted implementation paths
- **THEN** the `archive-commit-implementation-paths` check reads those paths from the
  commit and passes

### Requirement: The `run-state-ignored` check keeps run state out of `HEAD`

The handoff SHALL verify that run-local state such as `.opsx-run/` is ignored
or outside the repository.

#### Scenario: Run state stays outside the handoff
- **WHEN** `.opsx-run/` exists in the working tree but is ignored or outside the
  repository
- **THEN** the `run-state-ignored` check passes and run state is not a handoff blocker

### Requirement: The `evidence-at-head` check resolves committed evidence at `HEAD`

The handoff SHALL verify that committed evidence manifests resolve at `HEAD`
and that dead paths are reported as unqualified evidence.

#### Scenario: Committed evidence resolves at HEAD
- **WHEN** every committed evidence manifest entry resolves at final `HEAD`
- **THEN** the `evidence-at-head` check passes

### Requirement: The `next-change-readiness` check admits an unauthored or active next change

The handoff SHALL verify that the next change’s planned slug is free, already
holds that same planned change as the active in-progress change, or carries
only an archived directory, that every dependency of the next change is
archived or recorded as an accepted deferral, and that the next change’s own
artifacts are not required at `HEAD`.

#### Scenario: An archived directory at the next slug is free
- **WHEN** the next change’s planned slug carries only an archived directory
- **THEN** the `next-change-readiness` check passes

### Requirement: The `local-only-delivery` check requires no remote

The handoff SHALL verify that delivery is local — the work committed on the
local branch and contained in `HEAD`, with an existing upstream informational
only — and the audit SHALL NOT require a remote branch, a configured upstream,
a push, or a pull request.

#### Scenario: A configured upstream stays informational
- **WHEN** the local branch has a configured upstream and the work is contained in `HEAD`
- **THEN** the `local-only-delivery` check passes and no push or pull request is required

### Requirement: The `fresh-checkout-checks` check runs on a fresh checkout

The handoff SHALL verify that a fresh checkout can run the change’s focused
checks and `openspec validate --all --strict`, or that the audit records
exactly why that check is unqualified.

#### Scenario: A fresh checkout runs the focused checks
- **WHEN** a fresh checkout is created from final `HEAD`
- **THEN** the change’s focused checks and `openspec validate --all --strict` run there,
  or the audit records exactly why the check is unqualified

### Requirement: Every manifest member declares a non-empty path and digest

Every indexed member of an evidence manifest SHALL declare a non-empty string
`path` and a non-empty string `sha256`; a missing key, empty string, `null`,
or non-string value SHALL be classified as malformed and SHALL never pass. A
malformed or unreadable manifest SHALL be a check result, never a crash and
never a silent pass.

#### Scenario: A malformed member entry never passes
- **WHEN** a committed manifest indexes a member whose `sha256` is missing, empty,
  `null`, or not a string
- **THEN** the evidence check classifies the manifest malformed and it never passes

### Requirement: The hygiene writer repairs in phases

The hygiene writer SHALL repair in phases: a safe baseline that commits the
accepted implementation files, the plan, and the `.opsx-run/` ignore entry;
then evidence that adds or supersedes evidence, updates manifests and
checksums, and records what remains unqualified.

#### Scenario: The safe baseline carries the plan and the ignore entry
- **WHEN** the hygiene writer commits the safe baseline
- **THEN** the commit contains the accepted implementation files, the plan, and the
  `.opsx-run/` ignore entry

### Requirement: The hygiene writer’s repair conduct is bounded

A repairable evidence blocker SHALL NOT prevent the safe-baseline commit. The
writer SHALL stage explicit pathspecs, refuse to invent scope, preserve
historical originals byte-for-byte, never change product behavior, and amend
only a commit it created in the current round while that commit is still
`HEAD`.

#### Scenario: The writer preserves historical originals
- **WHEN** the hygiene writer repairs evidence
- **THEN** it preserves historical originals byte-for-byte and changes no product
  behavior

### Requirement: A fresh audit follows every hygiene repair

A fresh audit SHALL follow every hygiene repair of release blockers.

#### Scenario: A repair is re-audited
- **WHEN** the hygiene writer repairs release blockers
- **THEN** a fresh audit follows the repair

### Requirement: An operator waiver is recorded verbatim and converts nothing

An operator waiver to archive without committing source SHALL be recorded
verbatim, and it SHALL NOT be converted into a claim that the implementation
is delivered or that the next change may start. The next change starts only
after the operator grants new authority to commit and a fresh handoff
verification passes.

#### Scenario: A waiver does not start the next change
- **WHEN** the operator waives committing source and the archive proceeds
- **THEN** the next change starts only after new commit authority and a passing handoff
  verification

### Requirement: Post-archive work never silently rewrites accepted source

Post-archive work SHALL not silently rewrite accepted or prior source, and a
correction is a new commit.

#### Scenario: A post-archive correction is a new commit
- **WHEN** post-archive work must correct accepted or prior source
- **THEN** the correction lands as a new commit and no accepted source is silently
  rewritten

### Requirement: An orchestrator-owned change’s decisions are the orchestrator’s to record

For an orchestrator-owned change the orchestrator SHALL decide and record at
least its authoring or amendment of the change’s artifacts, its implementation
and each scoped fix, its evidence retention and repair disposition, its commit
boundaries including local amendments of its own commits, and whether the next
change’s authoring may start.

#### Scenario: The orchestrator records its own decisions
- **WHEN** the orchestrator drives an orchestrator-owned change
- **THEN** it decides and records commit boundaries, evidence disposition, and
  next-change authoring without an operator question

### Requirement: The orchestrator stops only for a human-only decision

The orchestrator SHALL stop only for a human gate, an unmet dependency, a
plan/artifact contradiction, a safety or credential exposure, a handoff
blocker with no scoped repair, or another human-only decision.

#### Scenario: An unmet dependency stops the orchestrator
- **WHEN** a dependency of the current change is unmet
- **THEN** the orchestrator stops and reports it rather than asking an internal question

### Requirement: Amending is limited to the worker’s own current-round commit

The orchestrator and its workers SHALL NOT rewrite commits they do not own,
and SHALL NOT amend a commit that has descendants; amending is limited to a
commit created by the same worker in the current round while that commit is
still `HEAD`.

#### Scenario: A commit with descendants is never amended
- **WHEN** a correction belongs to a commit that has descendants
- **THEN** the worker creates a new local commit instead of amending it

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
