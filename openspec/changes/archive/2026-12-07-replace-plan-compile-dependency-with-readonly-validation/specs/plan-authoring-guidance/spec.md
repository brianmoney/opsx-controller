## MODIFIED Requirements

### Requirement: The reference defines the plan-authoring contract

The project SHALL provide a client-neutral reference that documents the required
plan frontmatter, the `## Phase N:` and `### Change:` structure, change-body
field ordering, the closing sections, the required document section set, and the
three supported dependency forms. The reference SHALL state that the authored
Markdown document is the direct input to the model-level `opsx-orchestrator` and
that no compile step, compiled manifest, or TOML artifact belongs to authoring.

The required section set SHALL be `## Purpose`, `## Capability Ownership`, at
least one `## Phase N:` section containing at least one `### Change:` block,
`## Recommended Sequence`, `## Overall Completion Criteria`,
`## Explicit Non-Goals`, and `## Suggested Manual Gates`. `## Capability
Ownership` SHALL be required in every implementation plan, including a plan that
proposes no new capability; the capability disposition table inside it SHALL be
optional.

#### Scenario: A model reads the reference before authoring

- **WHEN** a model follows the project guidance to author a plan
- **THEN** it can find the document structure, dependency syntax, required
  section set, and validation conventions in one reference without relying on an
  invocation-scoped command body

#### Scenario: A plan uses dependency syntax

- **WHEN** an authored plan expresses a change dependency
- **THEN** the reference identifies the three supported dependency forms and
  states that only exact backticked change slugs and `Phase N` references create
  dependency edges

#### Scenario: A plan proposes no capability but still declares ownership

- **WHEN** an author writes a plan that introduces no new capability
- **THEN** the plan still carries a `## Capability Ownership` section, the
  disposition table inside it is optional, and the reference states that the
  read-only validator accepts that shape

### Requirement: The reference guides loop-aware plan scoping and validation

The reference SHALL provide heuristics for one-concern, single-loop changes;
executable success parameters; create-stage scope discipline; real-only
dependency edges; judgment-based manual gates; the runnable-horizon rule;
security and data-integrity sequencing; and self-verification using the read-only
structural validator described in this capability. It SHALL NOT describe a
compile self-check, a compiled manifest, or a separate TOML authoring workflow as
part of authoring.

#### Scenario: A model scopes a multi-stage request

- **WHEN** a request contains multiple implementation concerns or stages
- **THEN** the model can use the reference to split work into appropriately
  sized changes with executable success parameters and real dependencies

#### Scenario: A model verifies a plan

- **WHEN** the model finishes authoring a plan
- **THEN** it performs the documented structural self-check with the read-only
  validator and reports any unavailable entry point honestly instead of claiming
  a check it did not run

### Requirement: Repository documentation points plan authoring at the shared reference

Every repository document, skill package, or plugin README that describes
writing plan documents SHALL direct readers to the client-neutral
`core/plan-authoring.md` reference rather than restating the authoring convention
or omitting the authoring path. Repository documentation SHALL describe
plan-level orchestration (`opsx-plan` / `opsx-run`) and SHALL route per-change
propose, apply, archive, and verify work to upstream OpenSpec rather than teaching
a controller-owned per-change workflow.

#### Scenario: Authoring documentation points at the reference

- **WHEN** a reader consults a repository document that covers plan authoring
- **THEN** it points at `core/plan-authoring.md` as the source of the
  convention

#### Scenario: Division of labor is documented

- **WHEN** a reader consults the controller documentation for how per-change
  work is performed
- **THEN** the documentation directs them to upstream OpenSpec commands and
  skills for propose, apply, archive, and verify, and reserves `opsx-plan` /
  `opsx-run` for plan-level orchestration and the supported single-change loop

### Requirement: Authors record advisory sizing and may preauthorize exact split replacements

The plan-authoring reference and every adapter-facing plan-authoring surface
SHALL direct authors to record an **advisory** sizing observation for each change
before implementation and to record that observation in the plan or the
`opsx-orchestrator` run. The observation SHALL NOT be a blocking gate or a
mandatory split trigger.

One cohesive feature SHALL be one node by default. A split SHALL be proposed only
for genuinely orthogonal capabilities or independent deploy/rollback units.

The reference and `/opsx-plan` command SHALL document an optional
`split_authorizations` frontmatter list. Each entry SHALL name exactly one parent
change, two or more exact child slugs, each child's dependencies, an obligation
map that assigns every parent obligation to exactly one child, a non-empty
aggregate exit proving the parent's original success parameters after all
children archive, and an optional exact donor-path rehome map. Each obligation
identifier SHALL be text the parent change already carries in its `**Scope:**` or
`**Success parameters:**` paragraph, so the mapping is checkable from the document
alone. The surfaces SHALL require the author to verify that the parent and child
slugs do not collide with active or archived changes and that the split preserves
the phase, acceptance tier, gates, and human boundary.

The surfaces SHALL state that `split_authorizations` is model-level plan data
read by `opsx-orchestrator` and checked by the read-only structural validator: it
adds no compiled-manifest key, no compile step consumes it, and authors SHALL NOT
express a split as conditional prose or conditional DAG nodes. When selected, the
tracked plan SHALL contain only the chosen nodes.

The `/opsx-plan` command SHALL report the declared split authorizations, or that
the plan declares none, in its final response and SHALL stop treating an
authorization as valid if any slug or obligation mapping is defective.

#### Scenario: An author records a cohesive change as one node
- **WHEN** an author writes a large but cohesive feature that touches several
  surfaces
- **THEN** the authoring surface records the advisory observation and keeps the
  change as one node

#### Scenario: An author declares an exact replacement
- **WHEN** the author intends a parent change to be replaceable by two named
  child changes for orthogonal work
- **THEN** the frontmatter names the exact parent, exact children, dependency
  map, obligation map, and aggregate exit

#### Scenario: An author uses conditional prose
- **WHEN** a plan contains prose such as "split this if it gets hard" without
  exact child slugs, obligations, and an aggregate exit
- **THEN** the authoring surface rejects it as conditional prose rather than a
  valid authorization

#### Scenario: Split authorizations add no compiler surface
- **WHEN** an author reads the frontmatter and validation guidance
- **THEN** the surface explains that `split_authorizations` is read by the
  model-level orchestrator and checked by the read-only validator, and adds no
  TOML manifest key or conditional node

#### Scenario: The authoring command reports the declarations
- **WHEN** a model authors a plan through `/opsx-plan`
- **THEN** the command instructs it to validate every split authorization and
  report the declared replacements, or that the plan declares none

## ADDED Requirements

### Requirement: Plan authoring is self-checked by a read-only structural validator

The project SHALL provide a read-only structural validator for implementation
plan documents, invoked as `opsx-validate <plan-path>` and resolvable from a
repository checkout as `scripts/opsx-validate <plan-path>` before any installer
deploys it.

The validator SHALL check, at minimum:

- the documented section set — `## Purpose`, `## Capability Ownership`, at least
  one `## Phase N:` section containing at least one `### Change:` block,
  `## Recommended Sequence`, `## Overall Completion Criteria`,
  `## Explicit Non-Goals`, and `## Suggested Manual Gates` — each present and
  present at most once, with `## Capability Ownership` required even when the
  plan proposes no capability and the disposition table inside it optional;
- every `### Change:` heading an exact, unique, kebab-case change slug, with a
  malformed heading or a duplicate slug reported;
- each change body carrying its `**Purpose:**`, `**Depends on:**`,
  `**Capability:**` or `**Capabilities:**`, `**Scope:**`, `**Out of scope:**`,
  and `**Success parameters:**` fields once each, with at most one optional
  `**Acceptance:**` field;
- every backticked dependency slug in a `**Depends on:**` paragraph resolving to
  a change declared in the same document;
- every `Phase N` dependency reference resolving to a declared phase;
- a dependency graph with no cycle, including a change that depends on itself;
- every `human_gates` entry resolving to a `### Change:` heading in the same
  document, with no duplicate entry;
- the plan `acceptance` value, and every node `**Acceptance:**` value, within the
  `poc`/`phase`/`release` domain, with an absent `acceptance` field resolving to
  `poc`;
- every `split_authorizations` entry exact, over data the plan document itself
  carries: exactly one entry per parent slug, with a parent that is a declared
  `### Change:` heading; `children` present and non-empty with at least two exact
  kebab-case slugs, unique within the entry, none equal to the parent, and no
  child reused across entries; `child_dependencies` and `obligation_map` keyed by
  exactly those children; no child depending on the parent; every referenced
  dependency resolving to a declared change or an authorized child; every
  backticked predecessor of the parent in its `**Depends on:**` paragraph kept by
  at least one child; a replaced graph with no cycle; every `obligation_map`
  identifier appearing verbatim in the parent change's `**Scope:**` or
  `**Success parameters:**` text and in exactly one child's list, with no child
  list empty; and a non-empty `aggregate_exit` after trimming, where a null value
  or a comment-only value counts as empty.

The validator SHALL prove only what the plan document makes checkable. It SHALL
NOT prove, and SHALL NOT be documented as proving, that no obligation in the
parent's prose was left unmapped — that completeness of the obligation map is a
review judgment, not a validator proof — because the document marks no obligation
spans and classifying prose as a requirement, finding, success parameter, or
deferral is a judgment. Completeness of the obligation map, whether each
individual child needs each predecessor, and successor rewiring SHALL remain the
`opsx-orchestrator`'s selection check and `opsx-split-materializer`'s
materialization check, so a validator pass is necessary and not sufficient for
split authority. The reference SHALL state this in the terms the plan uses for
split-authorization exactness: the validator proves that every mapped parent
obligation is resolved to exactly one child and traceable to the parent's own
text; completeness of the obligation map is a review judgment, not a validator
proof.

Each failure SHALL produce a diagnostic naming the offending slug, edge, gate,
section, or split field. A valid document SHALL exit zero; a document with at
least one diagnostic SHALL exit non-zero; an invocation that names no plan path,
or names a path that cannot be read, SHALL be a usage error with a non-zero exit
distinct from a validation failure.

The validator SHALL write no file, keep no state, spawn no process, require no
network or model, and materialise no authoritative or secondary copy of the
plan. It SHALL depend only on the Python standard library and be self-contained
so an installer can deploy it as data. Two runs over the same document SHALL
report the same diagnostics and leave the repository worktree unchanged.

No plan-authoring surface, and no split-verification instruction, SHALL require
compilation, a compiled manifest, a TOML artifact, or a compile adapter for
authoring or split proof.

#### Scenario: A valid plan document exits zero

- **WHEN** an author validates a plan that satisfies the section set, slug,
  dependency, phase, gate, acceptance, and split checks
- **THEN** the validator prints no diagnostic and exits zero

#### Scenario: A duplicate change slug is reported

- **WHEN** two `### Change:` headings in one plan declare the same slug
- **THEN** the validator exits non-zero with a diagnostic naming that slug

#### Scenario: A dependency cycle is reported

- **WHEN** planned changes depend on each other in a cycle, or a change depends
  on itself
- **THEN** the validator exits non-zero with a diagnostic naming the cycle's
  change slugs

#### Scenario: An unknown dependency is reported

- **WHEN** a `**Depends on:**` paragraph names a backticked slug with no
  `### Change:` heading in the document
- **THEN** the validator exits non-zero with a diagnostic naming that slug and
  the dependent change

#### Scenario: An unknown human-gate slug is reported

- **WHEN** `human_gates` names a slug that matches no `### Change:` heading
- **THEN** the validator exits non-zero with a diagnostic naming that gate slug

#### Scenario: A malformed split authorization is reported

- **WHEN** a `split_authorizations` entry has no declared parent or two entries
  naming one parent, fewer than two, duplicate, or malformed children (a child
  that is not an exact kebab-case slug, or that equals its parent or another
  entry's child), a foreign or missing
  `child_dependencies` or `obligation_map` key, a child depending on the parent, a
  dependency that resolves to nothing, a parent predecessor kept by no child, a
  child-graph cycle, an obligation identifier absent from the parent's `**Scope:**`
  or `**Success parameters:**` text, an obligation assigned to two children, a
  child with no obligation, or an `aggregate_exit` that is empty or whitespace-only
- **THEN** the validator exits non-zero with a diagnostic naming the offending
  split field

#### Scenario: The validator proves the mapped obligation partition

- **WHEN** a `split_authorizations` entry maps obligation identifiers that each
  appear verbatim in the parent change's `**Scope:**` or `**Success parameters:**`
  text and that are each assigned to exactly one child
- **THEN** the validator accepts them, and it reports a mapped identifier absent
  from the parent's own text, an identifier assigned to two children, a child with
  no obligation, and an `aggregate_exit` that is empty after trimming

#### Scenario: The validator does not claim obligation completeness

- **WHEN** a split entry maps exactly one real parent obligation and omits another
  obligation the parent's prose expresses
- **THEN** the validator does not report a diagnostic for the omission, and the
  orchestrator or materializer still rejects the entry, because completeness of
  the obligation map is their review judgment and not a validator proof

#### Scenario: A missing required section is reported

- **WHEN** a plan omits a required section such as `## Capability Ownership` or
  `## Overall Completion Criteria`
- **THEN** the validator exits non-zero with a diagnostic naming that section

#### Scenario: Validation is repeatable and writes nothing

- **WHEN** the validator runs twice over the same plan document
- **THEN** both runs report the same diagnostics, no file is created, modified,
  or deleted, and no process is spawned by the validator

#### Scenario: No authoring surface requires a compile

- **WHEN** an author reads any plan-authoring surface or split-verification
  instruction owned by this capability's change
- **THEN** the self-check it names is the read-only validator and no compile
  step, compiled manifest, or TOML artifact is required for authoring or split
  proof
