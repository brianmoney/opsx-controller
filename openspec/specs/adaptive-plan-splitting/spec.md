# adaptive-plan-splitting Specification

## Purpose

Define how a plan-level `opsx-orchestrator` run decides that a planned change is
the wrong unit of work and replaces it with a preauthorized, exact set of child
changes. One cohesive feature is one node by default; splitting is optional and
precise when used, and is reserved for genuinely orthogonal capabilities or
independent deploy/rollback units. The capability covers the exact
`split_authorizations` model-level plan frontmatter contract, eligibility and
obligation/dependency preservation, and the single authorized writer
(`opsx-split-materializer`) that freezes a restorable donor and binds a clean
plan revision before any child is dispatched.

## Requirements

### Requirement: Changes record an advisory sizing observation

Before dispatching implementation for a planned change, the plan-level orchestrator
SHALL record an advisory sizing observation covering the change's obligations,
expected touched surfaces, expected review surface, and whether it plausibly closes
in one review cycle. The observation SHALL NOT be a blocking gate, a numeric score,
or a mandatory split trigger. One cohesive feature SHALL be one node by default,
even when a fixed-size heuristic would call it large.

#### Scenario: A large cohesive change stays one node
- **WHEN** a prominent feature spans API, page, tests, and docs but is one
  cohesive concern
- **THEN** the orchestrator records the observation and dispatches it as one
  node, without a split

#### Scenario: Orthogonal capabilities are separated
- **WHEN** a planned change combines two unrelated capabilities that can be
  delivered and rolled back independently
- **THEN** the orchestrator may propose an exact split before implementation

#### Scenario: A well-sized change continues
- **WHEN** the observation finds one concern, bounded obligations, and a
  plausible single-cycle review surface
- **THEN** the orchestrator records the observation and dispatches implementation
  without selecting a split

### Requirement: Split authorizations are exact, model-level named replacements

Plan authoring SHALL support an optional `split_authorizations` frontmatter list. Each
entry SHALL name exactly one parent change slug present in the plan; two or more
unique, exact child change slugs; each child's exact plan dependencies; an obligation
map assigning every parent obligation to exactly one child; a non-empty aggregate exit
that proves the parent's original success parameters after all children archive; and an
optional exact donor-path rehome map.

#### Scenario: An exact preauthorization is selectable
- **WHEN** a plan authorizes a parent to be replaced by two exact child slugs
  with a complete obligation map, dependency map, and aggregate exit
- **THEN** the orchestrator may select that entry when the parent is eligible,
  without another human approval

#### Scenario: A vague split instruction is not authority
- **WHEN** a plan says only that a change may be split if needed, without exact
  child slugs, dependencies, obligations, and an aggregate exit
- **THEN** no replacement is authorized and the orchestrator fails closed with a
  proposed decision

#### Scenario: The selected plan contains only chosen nodes
- **WHEN** a split is selected and its plan revision is bound
- **THEN** the tracked plan contains the exact child nodes and no parent or
  unchosen conditional node, and the committed document remains an ordinary
  unconditional plan that the read-only validator accepts

#### Scenario: The validator proves the mapped obligation partition
- **WHEN** a `split_authorizations` entry maps obligation identifiers that each
  appear verbatim in the parent's `**Scope:**` or `**Success parameters:**` text
  and that are each assigned to exactly one child
- **THEN** the validator accepts them, and it rejects a mapped identifier absent
  from the parent's own text, an identifier assigned to two children, a child with
  no obligation, and an `aggregate_exit` that is empty after trimming

#### Scenario: The authorization is checked without a compiler
- **WHEN** a plan declares `split_authorizations` and no compiler, compile
  adapter, or controller model is available
- **THEN** the read-only validator checks the entry's document-checkable
  exactness and reports any defective parent, child, dependency, obligation
  identifier, or aggregate-exit field, and the orchestrator or materializer still
  judges whether the obligation map is complete

#### Scenario: A validator pass is not split authority by itself
- **WHEN** a split entry passes every validator check but leaves an obligation the
  parent's prose expresses unmapped
- **THEN** the validator reports nothing for the omission and the orchestrator
  rejects the entry, because completeness of the obligation map is a review
  judgment and not a validator proof

### Requirement: Split eligibility preserves tier, gates, human boundary, and history

A split SHALL be eligible only when the parent is planned and not in the resolved
human-gate set; the parent is unaccepted and unarchived; no child is human-gated,
already active, archived, or already planned; each child stays in the parent's phase
with the same effective acceptance tier; the plan's `acceptance`, phase tier, gates,
`human_gates`, trust or privacy posture, and acceptance policy are unchanged; and no
archived change, archived delta, or synced specification is edited.

#### Scenario: A human-gated parent is never split
- **WHEN** the parent is in the resolved human-gate set
- **THEN** the orchestrator does not select a split and reports the human-gated
  stop instead of treating the split as internal autonomy

#### Scenario: An accepted or archived parent is not replaced
- **WHEN** the parent is already archived or its accepted implementation is
  frozen
- **THEN** the split is refused and the archived change remains untouched

#### Scenario: General autonomy is not split authority
- **WHEN** the orchestrator's autonomy would otherwise allow an internal
  decision, but no exact `split_authorizations` entry exists
- **THEN** no split is performed and a proposed re-scope/authority decision is
  returned

#### Scenario: A provisioned named supervisor selects the same exact entry
- **WHEN** a named supervision capability explicitly declares the split action
  and receives the exact authorization for an eligible parent
- **THEN** it may select that entry without another human approval and gains no
  authority beyond the exact entry

#### Scenario: An undeclared supervisor capability fails closed
- **WHEN** a supervisor role exists but declares no split capability, or the
  requested entry differs from the exact authorization
- **THEN** the selection is refused and the proposed decision is returned

#### Scenario: The split does not change a gate or tier
- **WHEN** selecting an entry would add or remove a human gate, change a phase
  gate, or change the effective acceptance tier
- **THEN** the entry is rejected before any materialization

### Requirement: The replacement preserves obligations and remaps dependencies

For a selected entry, every parent obligation SHALL map to exactly one child, and the
union of child obligations SHALL equal the parent's obligation set with no missing,
extra, or duplicated obligation.

The aggregate exit SHALL be a plan-level completion condition proving the parent's
original success parameters after all children archive, and the parent's checked tasks
SHALL NOT be reused as child acceptance.

#### Scenario: Every parent obligation is owned once
- **WHEN** a parent has three requirements, two success parameters, and one
  carried finding, and the obligation map assigns all six exactly once
- **THEN** the replacement passes the obligation-preservation check

#### Scenario: An orphaned obligation blocks the split
- **WHEN** one parent requirement is absent from every child's obligation map
- **THEN** the replacement is rejected and the missing obligation is reported

#### Scenario: A duplicated obligation blocks the split
- **WHEN** the same parent finding appears in two children's obligation maps
- **THEN** the replacement is rejected and the duplication is reported

#### Scenario: Dependency remap preserves each edge
- **WHEN** the parent had one predecessor and two successors
- **THEN** each entry child keeps the predecessor, no child depends on the
  parent, and each successor depends on all children

#### Scenario: A dropped successor edge is rejected
- **WHEN** a successor's dependency on the parent is removed without depending
  on the full child set
- **THEN** the replacement is rejected rather than silently widening or
  narrowing the graph

#### Scenario: Old checkmarks are not child acceptance
- **WHEN** the parent has checked tasks and the donor source is rehomed into a
  child
- **THEN** the child's tasks are authored fresh and remain incomplete until the
  child's own review evidence accepts them

### Requirement: Materialization freezes the donor and binds a clean revision before child dispatch

Before rehoming a dirty candidate, the materialization handoff SHALL record a restorable
freeze containing the donor identity, source and evidence hashes, and blob or copy
lineage. A dirty candidate without a complete freeze record SHALL block the split.

#### Scenario: A dirty candidate is frozen before rehoming
- **WHEN** the parent has uncommitted implementation paths and the authorization
  names exact rehome paths
- **THEN** the materializer records the donor identity, path hashes, and
  restorable lineage before moving any path

#### Scenario: A dirty candidate without a freeze is blocked
- **WHEN** rehoming would move uncommitted candidate source and no freeze record
  exists
- **THEN** the materializer returns blocked and moves nothing

#### Scenario: No child starts from an unbound revision
- **WHEN** the plan revision is written but not committed or the validated
  node/edge set is not verified and bound
- **THEN** the orchestrator dispatches no child change

#### Scenario: Verification runs without a compiler
- **WHEN** the materializer verifies the selected plan revision and no
  `opsx-plan` executable, compile adapter, or controller model is available
- **THEN** it runs the read-only validator over the committed plan document,
  binds the validated node set, edge set, and plan hash, and returns
  `materialized` without producing a manifest

#### Scenario: A verification that cannot resolve the validator is blocked
- **WHEN** neither `opsx-validate` nor the checkout `scripts/opsx-validate`
  resolves for the materializer
- **THEN** it returns `blocked` naming the missing entry point rather than
  claiming a verified graph

#### Scenario: No generic writer is substituted
- **WHEN** `opsx-split-materializer` is unavailable and no named supervision
  capability declares the split action
- **THEN** the orchestrator does not dispatch `opsx-repo-hygiene`,
  `opsx-implementer`, or another worker as an improvised materializer; it
  records the blocked handoff and returns the proposed decision

### Requirement: Selection, ledger state, resume, and idempotence fail closed

The ledger SHALL record a split selection with the authorization hash, parent, exact
children, obligation map, dependency map, aggregate exit, base and selected plan hashes,
freeze manifest, materialization commit, verification result, and state.

The only valid state progression SHALL be `selected`, `frozen`, `materialized`, then
`bound`. The orchestrator SHALL refuse a second non-terminal selection for the same
parent.

#### Scenario: Resume after binding is a no-op
- **WHEN** a resume reads a `bound` split record whose selected plan hash
  matches `HEAD`
- **THEN** no materialization is repeated and the orchestrator proceeds to the
  already-authorized child sequence

#### Scenario: Resume after a partial materialization reconciles
- **WHEN** a resume finds a `frozen` or `materialized` record with matching
  captured hashes
- **THEN** the orchestrator resumes at the earliest incomplete state after
  verifying the freeze and plan hashes

#### Scenario: Plan drift fails closed
- **WHEN** the current plan hash differs from the selected authorization's
  captured plan hash
- **THEN** the orchestrator stops the split, records the drift, and returns a
  proposed decision instead of selecting again silently

#### Scenario: A colliding child slug fails closed
- **WHEN** an active directory at a planned child slug declares a different
  change, or the slug is already archived
- **THEN** the split is refused without renaming, moving, or overwriting that
  change

#### Scenario: An unlisted child slug is refused
- **WHEN** the proposed child set differs from the exact authorized child list
- **THEN** the orchestrator refuses the replacement

#### Scenario: A second pending selection is refused
- **WHEN** a split record for the same parent is not yet `bound` or terminal
- **THEN** a second selection for that parent is refused

### Requirement: Splitting is optional and orthogonal-only

A split SHALL be considered only for genuinely orthogonal work or independent
deploy/rollback units. There SHALL be no mandatory split threshold, no split-or-re-scope
decision keyed to a corrective-round count, and no corrective-round budget or
inheritance.

A split child SHALL NOT inherit a corrective-round budget, because there is no such
budget. The fix-while-narrowing rule applies to each node from its own blocker
identities.

#### Scenario: A cohesive change is not split
- **WHEN** a change is large but one cohesive concern
- **THEN** no split is required and the orchestrator drives it as one node

#### Scenario: Orthogonal work is split under exact authority
- **WHEN** the work is genuinely orthogonal and the plan contains an exact
  `split_authorizations` entry
- **THEN** the orchestrator selects the entry and `opsx-split-materializer`
  executes the split

#### Scenario: Unauthorized split records a proposed decision
- **WHEN** a split is indicated but the plan contains no exact authorization and
  its own split rules do not permit an unpreauthorized split
- **THEN** the orchestrator records the concrete proposed re-scope/authority
  decision, narrows to the accepted surface, carries the remainder forward, and
  continues without a terminal stop

#### Scenario: A plan-permitted unpreauthorized split is authored then materialized
- **WHEN** a split is indicated, the plan contains no exact
  `split_authorizations` entry, and the plan's own split rules or text permit an
  unpreauthorized split
- **THEN** the standard change-writer authors the child set with a complete
  obligation map, a dependency remap, and an aggregate exit, and
  `opsx-split-materializer` executes the split

#### Scenario: A plan-reserved split approval is honored
- **WHEN** the plan reserves split approval to its declared operator checkpoint
- **THEN** the orchestrator does not split autonomously; it honors that
  checkpoint, or narrows and carries the remainder forward

#### Scenario: Independent authorized work continues
- **WHEN** a blocked change awaits a re-scope/authority decision and another
  ready plan change is already authorized
- **THEN** the orchestrator may drive that independent change and does not treat
  the blocked change as authorization to widen scope

### Requirement: The split authorization is model-level plan data only

The `split_authorizations` field SHALL be model-level plan data only. It SHALL add no
compiled-manifest key, SHALL NOT be consumed by any compile step, and SHALL NOT create
conditional nodes or authorize materialization of prose into a replacement. It SHALL be
read by the plan-level `opsx-orchestrator` and checked by the read-only structural
validator described in `plan-authoring-guidance`.

#### Scenario: The field is not consumed by any compile step
- **WHEN** a plan declares `split_authorizations` and the plan-level orchestrator reads
  the template
- **THEN** no compile step consumes the field, no compiled-manifest key is added, and
  no conditional node is created from it

### Requirement: A selected entry leaves only the chosen nodes in the tracked plan

When an entry is selected, the tracked plan SHALL be revised to contain only the chosen
nodes; the parent and every unchosen node SHALL be absent.

#### Scenario: An unchosen node is absent after selection
- **WHEN** the plan carries a further unchosen change beside the parent and the entry is
  selected
- **THEN** the revised tracked plan contains the exact children and neither the parent
  nor the unchosen change

### Requirement: The validator proves the entry's slug and parent exactness

For each entry the validator SHALL prove one `split_authorizations` entry per parent
slug; a parent that is a declared `### Change:` heading; and non-empty, exact, unique
child slugs that are kebab-case, not equal to the parent, and not reused across entries.
Because an authorized child may be a preauthorized slug with no `### Change:` heading
yet, that check SHALL cover slug form and uniqueness rather than the existence of a
child heading.

#### Scenario: A child slug reused across entries is rejected
- **WHEN** two `split_authorizations` entries name the same child slug
- **THEN** the validator reports the reuse instead of accepting either entry

### Requirement: The validator proves the child dependency graph

The validator SHALL prove `child_dependencies` and `obligation_map` keyed by exactly
those children, with every dependency value resolving to a declared change or a declared
child; an acyclic child graph; and every backticked predecessor of the parent in its
`**Depends on:**` paragraph kept by at least one child.

#### Scenario: A cyclic child graph is rejected
- **WHEN** two children of one entry each declare the other in `child_dependencies`
- **THEN** the validator reports the cycle rather than accepting the entry

### Requirement: The validator proves the mapped obligation partition and aggregate exit

The validator SHALL prove every mapped obligation identifier present verbatim in the
parent's own `**Scope:**` or `**Success parameters:**` text and assigned to exactly one
child, with no child list empty; and a non-empty `aggregate_exit` after trimming, where
a null value or a comment-only value counts as empty.

#### Scenario: An aggregate exit that is a comment only counts as empty
- **WHEN** an entry's `aggregate_exit` is null or carries only a TOML comment
- **THEN** the validator reports the field empty and does not accept the entry

### Requirement: A validator pass is not authority over obligation completeness

The validator SHALL NOT prove, and SHALL NOT be documented as proving, that no
obligation in the parent's prose was left unmapped — that is a review judgment, not a
validator proof. Completeness of the obligation map SHALL remain the orchestrator's
selection check and the materializer's verification, as SHALL whether each individual
child needs each predecessor and how successors are rewired, so a validator pass
SHALL NOT be treated as sufficient authority on its own.

#### Scenario: The materializer re-verifies an obligation map the validator passed
- **WHEN** an entry passes every validator check and the materializer revalidates the
  exact authorization before rehoming
- **THEN** the materializer checks the obligation map for completeness itself, because
  the validator's pass covers only the document

### Requirement: A split archives nothing and substitutes no authority

The parent SHALL NOT be archived or spec-synced as part of the split. The orchestrator's
general autonomy, a reviewer verdict, a passing audit, or a supervisor role SHALL NOT
substitute for an exact authorization.

#### Scenario: A selected split leaves the parent unarchived and unsynced
- **WHEN** an eligible unarchived parent is replaced by its exact children
- **THEN** the parent is neither archived nor spec-synced as part of the split

### Requirement: The replacement remaps every dependency edge

Every parent predecessor SHALL remain a prerequisite of each entry child that requires
it; no child SHALL depend on the parent; every existing successor of the parent SHALL
depend on all children. Unknown dependency slugs and cross-child dependencies not
declared in the authorization SHALL be rejected.

#### Scenario: An unknown dependency slug is rejected
- **WHEN** a child declares a prerequisite that no declared change or child provides
- **THEN** the replacement is rejected and the unknown slug is reported

### Requirement: One named authorized writer mutates the worktree

The materialization SHALL be performed by one named, explicitly authorized writer
(`opsx-split-materializer`) or by a named supervision capability that declares the
action. The plan-level conductor SHALL remain read-only, and only one writer SHALL mutate
the worktree at a time.

#### Scenario: A second writer is refused while one writer holds the split
- **WHEN** a second worker attempts to mutate the worktree while the materializer holds
  the split
- **THEN** the conductor stays read-only and only the one writer proceeds

### Requirement: The materializer revalidates, revises, rehomes, and commits

The materializer SHALL revalidate the exact authorization, revise the tracked plan,
rehome only exact authorized paths, and make a local commit with explicit pathspecs. The
materializer SHALL NOT push, archive, spec-sync, change product behavior, or edit
archived work.

#### Scenario: The local commit carries only the authorized pathspecs
- **WHEN** the authorization names exact rehome paths and the materializer commits
- **THEN** the commit carries exactly those pathspecs and nothing is pushed or archived

### Requirement: Verification reads the committed plan and confirms the approved remap

The materializer SHALL verify the selected plan revision with the read-only structural
validator: the validator run SHALL confirm that the committed document is structurally
valid and that the parent is absent, and the materializer SHALL compare its validated
node and edge set with the approved remap. The verification SHALL be a read of the
committed plan document and SHALL NOT produce, load, or require a compiled manifest.

#### Scenario: Verification compares the validated graph with the approved remap
- **WHEN** the committed revision validates cleanly and the materializer verifies it
- **THEN** it compares its validated node and edge set with the approved remap without
  producing a manifest

### Requirement: No child is dispatched before the revision is bound

The orchestrator SHALL dispatch no child work until the selected plan revision is
committed at `HEAD`, contains only the chosen nodes, and the validated node/edge set and
plan hash are verified and bound in the ledger.

#### Scenario: An unchosen node in the committed revision stops dispatch
- **WHEN** the revision is committed at `HEAD` but contains a node the authorization did
  not choose
- **THEN** the orchestrator dispatches no child change until the revision is corrected

### Requirement: Resume reads the ledger and reconciles or fails closed

On resume the orchestrator SHALL read the ledger before dispatching work: a `bound`
record with the same plan hash SHALL NOT be materialized again; a partially completed
record SHALL be revalidated against its captured hashes and resumed from the earliest
incomplete state; any parent, child, or plan-hash mismatch SHALL be plan drift and SHALL
fail closed with a proposed decision.

#### Scenario: A captured child set that differs from the plan is plan drift
- **WHEN** a resume finds a record whose captured child set differs from the current plan
- **THEN** the orchestrator records drift and returns a proposed decision

### Requirement: Slug collisions, unlisted children, and stale authorizations fail closed

Active or archived child-slug collisions, child slugs not listed in the exact
authorization, an unmet prerequisite change, and an authorization that no longer matches
the plan SHALL each fail closed rather than overwrite, reorder, or reuse a slug.

#### Scenario: An unmet prerequisite change fails closed
- **WHEN** a child's declared prerequisite change is not complete
- **THEN** the split fails closed rather than reordering the child ahead of it

### Requirement: The materializer is the sole executor of a split

When a split is selected, it SHALL be executed by `opsx-split-materializer`, which SHALL
be the sole executor of every structural split. A split SHALL be selected from an exact
`split_authorizations` entry when the plan provides one.

#### Scenario: A structural split is executed by no other worker
- **WHEN** an exact entry is selected for an eligible parent
- **THEN** `opsx-split-materializer` performs the structural edit and no other worker
  executes it

### Requirement: A plan-permitted unpreauthorized split is authored to the same invariants

Where a split is indicated and no exact entry exists, an unpreauthorized split SHALL be
permitted only where the plan's own split rules or plan text permit it; the standard
change-writer SHALL then author the child set to the same exactness invariants as an
authorization — a complete obligation map, a dependency remap, and an aggregate exit —
and the materializer SHALL execute it.

#### Scenario: The authored child set carries all three exactness invariants
- **WHEN** the plan's own split rules permit an unpreauthorized split
- **THEN** the change-writer authors a complete obligation map, a dependency remap, and
  an aggregate exit before the materializer executes the split

### Requirement: A plan-reserved split approval is honored, not invented

Where the plan reserves split approval to the operator, the orchestrator SHALL NOT split
autonomously: it SHALL honor the plan's declared operator checkpoint, or narrow the
change and carry the remainder forward. It SHALL NOT invent a materializer or a plan
edit.

#### Scenario: No plan edit or improvised materializer is invented
- **WHEN** the plan reserves split approval and the orchestrator cannot obtain it
- **THEN** the orchestrator neither edits the plan nor substitutes another worker for the
  materializer

### Requirement: An unauthorized split records a proposed re-scope decision

When a split is indicated but unauthorized, or the work is cohesive and should not
split, a proposed re-scope/authority decision SHALL be recorded as a ledger artifact
naming the parent, the proposed child slugs, the scope and obligation mapping, the
dependency remap, the aggregate exit, and the authority or plan permission that is
missing. It SHALL NOT be returned as a terminal stop and SHALL NOT block independent
authorized work.

#### Scenario: The proposed decision names the missing authority or permission
- **WHEN** a split is indicated and no exact authorization exists
- **THEN** the ledger artifact names the parent, the proposed children, both mappings,
  the aggregate exit, and the missing authority or plan permission
