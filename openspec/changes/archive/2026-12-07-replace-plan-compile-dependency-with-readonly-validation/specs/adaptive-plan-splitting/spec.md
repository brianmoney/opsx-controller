## MODIFIED Requirements

### Requirement: Split authorizations are exact, model-level named replacements

Plan authoring SHALL support an optional `split_authorizations` frontmatter list.
Each entry SHALL name:

- exactly one parent change slug present in the plan;
- two or more unique, exact child change slugs;
- each child's exact plan dependencies;
- an obligation map assigning every parent obligation to exactly one child;
- a non-empty aggregate exit that proves the parent's original success
  parameters after all children archive;
- an optional exact donor-path rehome map.

The field SHALL be model-level plan data only. It SHALL add no compiled-manifest
key, SHALL NOT be consumed by any compile step, and SHALL NOT create conditional
nodes or authorize materialization of prose into a replacement. It SHALL be read
by the plan-level `opsx-orchestrator` and checked by the read-only structural
validator described in `plan-authoring-guidance`. When an entry is selected, the
tracked plan SHALL be revised to contain only the chosen nodes; the parent and
every unchosen node SHALL be absent.

The validator SHALL prove the entry's document-checkable exactness: one
`split_authorizations` entry per parent slug; a parent that is a declared
`### Change:` heading; non-empty, exact, unique child slugs that are kebab-case,
not equal to the parent, and not reused across entries; `child_dependencies` and
`obligation_map` keyed by exactly those children, with every dependency value
resolving to a declared change or a declared child; an acyclic child graph; every
backticked predecessor of the parent in its `**Depends on:**` paragraph kept by at
least one child; every mapped obligation identifier present verbatim in the
parent's own `**Scope:**` or `**Success parameters:**` text and assigned to
exactly one child, with no child list empty; and a non-empty `aggregate_exit`
after trimming, where a null value or a comment-only value counts as empty.
Because an authorized child may be a preauthorized slug that has no
`### Change:` heading yet, the check SHALL cover slug form and uniqueness rather
than the existence of a child heading.

It SHALL NOT prove, and SHALL NOT be documented as proving, that no obligation in
the parent's prose was left unmapped — that is a review judgment, not a validator
proof. Completeness of the obligation map SHALL remain the orchestrator's
selection check and the materializer's verification, as SHALL whether each
individual child needs each predecessor and how successors are rewired, so a
validator pass SHALL NOT be treated as sufficient authority on its own.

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

### Requirement: Materialization freezes the donor and binds a clean revision before child dispatch

Before rehoming a dirty candidate, the materialization handoff SHALL record a
restorable freeze containing the donor identity, source and evidence hashes, and
blob or copy lineage. A dirty candidate without a complete freeze record SHALL
block the split.

The materialization SHALL be performed by one named, explicitly authorized
writer (`opsx-split-materializer`) or by a named supervision capability that
declares the action. The plan-level conductor SHALL remain read-only, and only
one writer SHALL mutate the worktree at a time. The materializer SHALL revalidate
the exact authorization, revise the tracked plan, rehome only exact authorized
paths, make a local commit with explicit pathspecs, and verify the selected plan
revision with the read-only structural validator: the validator run SHALL confirm
that the committed document is structurally valid and that the parent is absent,
and the materializer SHALL compare its validated node and edge set with the
approved remap. The verification SHALL be a read of the committed plan document
and SHALL NOT produce, load, or require a compiled manifest. The materializer
SHALL NOT push, archive, spec-sync, change product behavior, or edit archived
work.

The orchestrator SHALL dispatch no child work until the selected plan revision is
committed at `HEAD`, contains only the chosen nodes, and the validated node/edge
set and plan hash are verified and bound in the ledger.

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
