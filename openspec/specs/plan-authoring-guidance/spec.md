# plan-authoring-guidance Specification

## Purpose
Provide a single client-neutral, discoverable contract for writing compilable
and appropriately scoped OpenSpec implementation plans across all adapters.

## Requirements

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

### Requirement: The reference distinguishes command namespaces and current OpenSpec facts

The reference and every adapter-facing plan-authoring surface SHALL distinguish
upstream OpenSpec per-change commands from opsx-controller plan-level commands.
The surfaces SHALL direct authors to the installed `plan-authoring.md`
reference, state that authoring command spellings must match the client
registration in the repository, and document current OpenSpec facts including
`skip_specs: true` for docs-only or refactor changes and nested capability
folders under `openspec/specs/`.

#### Scenario: A model selects a command from project guidance

- **WHEN** a model reads an installed project's guidance before proposing,
  applying, archiving, compiling, or running work
- **THEN** it is pointed to the shared plan-authoring reference and can
  distinguish upstream per-change commands from opsx-controller plan-level
  commands

#### Scenario: Adapter guidance uses registered command spelling

- **WHEN** a model follows an adapter's plan-authoring surface
- **THEN** the surface tells it to verify the actual client registration rather
  than assuming one client's slash-command namespace

#### Scenario: A docs-only change has no behavior delta

- **WHEN** a model authors a docs-only or refactor OpenSpec change
- **THEN** the reference explains when to declare `skip_specs: true` instead
  of inventing a behavioral requirement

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

### Requirement: Every adapter installs the reference in discoverable support paths

The OpenCode, Claude Code, and Codex CLI adapters SHALL deploy the same
reference into their global and project-level controller support directories.
Their project guidance snippets and plan-authoring surfaces SHALL point to the
project-level reference first and the global reference second. The installer
output and verification mode SHALL identify the deployed reference path and its
installation status.

#### Scenario: Global adapter installation deploys the reference

- **WHEN** an operator runs any adapter installer globally
- **THEN** the reference is present in that adapter's user-level
  `opsx-controller` support directory

#### Scenario: Project adapter installation deploys the reference

- **WHEN** an operator installs any adapter into a project
- **THEN** the reference is present in that project's adapter support
  directory and the installer verifies it

#### Scenario: A missing reference is reported honestly

- **WHEN** neither the project-level nor global reference exists
- **THEN** the plan-authoring surface reports that the shared guidance is
  unavailable instead of reproducing a second convention or claiming it was
  read

### Requirement: The reference documents the manual task marker

The plan-authoring reference SHALL document the `(manual)` task marker
convention and SHALL direct authors of changes intended for an unattended
model-level run to either keep side-effecting live-runtime verification out of
`tasks.md` (expressing it as operator follow-up in the proposal or design, or
covering it with automated tests) or mark the corresponding task lines with
`(manual)`. The reference SHALL state that an unchecked automatable task fails the
run before archive, so an unmarked manual task in an unattended run is an
authoring defect.

The reference SHALL NOT describe the marker in terms of a deterministic
`opsx-plan` run, because that runtime is retired. The unattended run the marker
serves is the model-level `opsx-orchestrator` route, and the gate that reads the
marker is `task-completeness-gates`.

#### Scenario: Author plans live-runtime verification for an unattended change

- **WHEN** an author writes a tasks file for a change that will run
  unattended and one task requires planting fixtures in a live runtime
- **THEN** the reference directs the author to mark that task `(manual)` or
  move it out of the tasks file

#### Scenario: Author leaves a side-effecting task unmarked

- **WHEN** an unattended-run change has an unmarked task that an operator
  must perform by hand
- **THEN** the reference identifies this as an authoring defect that fails
  the run before archive

### Requirement: Repository documentation points plan authoring at the shared reference

Every repository document, skill package, or plugin README that describes
writing plan documents SHALL direct readers to the client-neutral
`core/plan-authoring.md` reference rather than restating the authoring convention
or omitting the authoring path. Repository documentation SHALL describe
plan-level orchestration as the model-level `opsx-orchestrator` route and SHALL
route per-change propose, apply, archive, and verify work to upstream OpenSpec
rather than teaching a controller-owned per-change workflow.

Repository documentation SHALL NOT instruct a reader to run a retired
deterministic executable: `opsx-plan`, `opsx-run`, and `opsx-watch-plan` are
deleted by this change, and a document that still names one SHALL be corrected or
deleted rather than left as a supported instruction.

#### Scenario: Authoring documentation points at the reference

- **WHEN** a reader consults a repository document that covers plan authoring
- **THEN** it points at `core/plan-authoring.md` as the source of the
  convention

#### Scenario: Division of labor is documented

- **WHEN** a reader consults the controller documentation for how per-change
  work is performed
- **THEN** the documentation directs them to upstream OpenSpec commands and
  skills for propose, apply, archive, and verify, and names the model-level
  `opsx-orchestrator` as the plan-level execution authority

### Requirement: Plan frontmatter declares human gates

The plan-authoring reference and every adapter-facing plan-authoring surface
SHALL document an optional `human_gates` frontmatter field whose value is a list
of exact change slugs declared in the same plan.

The field SHALL mean: the listed changes are operator-gated for a model-level
plan run and are not started by `opsx-orchestrator` without new operator
authority. It SHALL be distinct from `pause_before`:

- `pause_before` is a compiled-manifest gate placed through the
  `## Suggested Manual Gates` section; the deterministic controller that consumed
  it is retired, so no requirement SHALL treat an existing `pause_before` key as a
  live approval gate;
- `human_gates` is frontmatter read directly by the model-level orchestrator and
  does not add a TOML manifest key.

An absent or empty `human_gates` field SHALL mean no human gates. A value that
names a change not present in the plan SHALL be an authoring defect, not a
silently ignored entry. An explicit `HUMAN_GATES` invocation value is a runtime
override documented by the authoring surface but is not part of the plan
document.

The `/opsx-plan` authoring command SHALL instruct the author to declare
`human_gates` when the plan contains operator-gated changes, and SHALL require
the listed slugs to be verified against the plan’s `### Change:` headings.

#### Scenario: A plan declares its operator-gated change
- **WHEN** a plan contains changes one through four and change four requires an
  operator decision before it may start
- **THEN** its frontmatter declares `human_gates:` with the exact slug of change
  four, and the authoring surface explains that the model orchestrator stops
  before it

#### Scenario: A plan omits the field
- **WHEN** a plan has no operator-gated changes and omits `human_gates`
- **THEN** the field resolves to the empty list and every planned change is
  treated as orchestrator-owned

#### Scenario: An unknown slug is an authoring defect
- **WHEN** `human_gates` names a slug that does not match any `### Change:`
  heading in the plan
- **THEN** the authoring surface and the orchestrator treat it as a fail-closed
  error rather than ignoring it

#### Scenario: Human gates and pause_before are distinguished
- **WHEN** an author reads the frontmatter and manual-gate guidance
- **THEN** the reference explains that `human_gates` is the model-run stop list
  while `pause_before` belongs to the retired compiled-manifest gate, and that
  only `human_gates` is enforced after this change

#### Scenario: The authoring command requires the field to be considered
- **WHEN** a model authors a plan through `/opsx-plan`
- **THEN** the command instructs it to declare `human_gates` when applicable,
  verify every slug against the plan, and report the declared gates in its final
  response

#### Scenario: Explicit override is documented as runtime input
- **WHEN** an operator needs to clear or replace a plan’s gates for one run
- **THEN** the authoring surface documents the explicit `HUMAN_GATES` input as a
  runtime override rather than instructing the author to edit the plan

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

### Requirement: Sizing observations are advisory and acceptance has a per-node override

The plan-authoring reference and every adapter-facing plan-authoring surface
SHALL document advisory sizing observations for each planned change:

| Observation | Advisory only |
|---|---|
| Named surfaces | ~3 |
| Pages / endpoints / routes | ~3 |
| Acceptance scenarios | ~5 |
| Tasks | ~12 |
| Expected production diff | ~1000 changed lines (additions + deletions), excluding tests, fixtures, and docs |

A **named surface** is a distinct externally observable contract: an API endpoint
group, a CLI command group, a page/UI route, a freshness or persistence
contract, an error taxonomy, or a cache layer. A page that adds an API endpoint
counts as both.

The observations SHALL NOT be a mandatory split rule and SHALL NOT block
authoring. One cohesive feature SHALL be one node by default. A split SHALL be
proposed only when the work is genuinely orthogonal — two unrelated capabilities
— or must be delivered as independent deploy/rollback units.

Plan acceptance SHALL default to `poc`. A `### Change:` node MAY declare an
optional `**Acceptance:**` override (`poc`, `phase`, or `release`) that applies to
that node only; a `poc` node inside a `phase` plan is valid. The override SHALL
NOT lower a mandatory gate.

The `/opsx-plan` authoring command SHALL record and report the advisory
observation for every change and any change it proposed for a split, but a plan
SHALL be complete without a split.

#### Scenario: A five-page cohesive change stays one node
- **WHEN** an author plans one cohesive change that writes five pages
- **THEN** the authoring surface records the observation and does not require a
  split

#### Scenario: A cross-surface cohesive feature stays one node
- **WHEN** a coherent feature would own an API contract, a CLI command, a page,
  freshness semantics, and an error taxonomy
- **THEN** the authoring surface records the observation and keeps it as one node
  unless the capabilities are genuinely orthogonal

#### Scenario: Orthogonal capabilities propose a split
- **WHEN** a planned change combines two unrelated capabilities that can be
  delivered independently
- **THEN** the authoring surface proposes an exact split

#### Scenario: The plan records the advisory observation
- **WHEN** an author writes a change into a plan
- **THEN** the change section or the authoring response records its approximate
  named surfaces, pages or endpoints, acceptance scenarios, task count, and
  expected diff size

#### Scenario: A node overrides the plan tier
- **WHEN** a `phase` plan contains a small `poc` node
- **THEN** the node declares `**Acceptance:** poc` and pays only `poc` process

#### Scenario: A node override does not lower a gate
- **WHEN** a node override would remove a mandatory phase gate or safety floor
- **THEN** the override is void and the stricter gate applies

### Requirement: Change authoring enumerates the acceptance surface before writing

`opsx-change-writer` SHALL author exactly one concern per change. Before writing
the proposal, design, tasks, and spec deltas, it SHALL enumerate the acceptance
surface the change's behavior implies:

- the error taxonomy: every error class, envelope, and terminal state the change
  can produce;
- scope and registry cases: missing, invalid, valid, disabled, aliased,
  duplicate, and unauthorized cases that apply;
- cache invariants: key composition, collision behavior, invalidation,
  single-flight, stale-while-revalidate, and no-write or no-subprocess rules;
- parity checks: each pair of surfaces that must agree, such as API/CLI/page;
- guards: authentication, authorization, tenant, and limit checks.

The enumeration is the change's acceptance surface. The writer SHALL keep that
surface proportional to the change and SHALL NOT add release-grade hardening to a
`poc` change or enumerate speculative cases the plan has not accepted.

When the enumeration shows genuinely orthogonal capabilities or a need for
independent deploy/rollback units, the writer SHALL propose a split before
writing. A large cohesive surface alone SHALL NOT require a split. The proposal
SHALL name the candidate child slugs and the surface each child would own. The
writer SHALL NOT create the child changes and SHALL NOT author unrelated
capabilities in the hope that review will separate them.

The change's acceptance scenarios and tasks SHALL cover only the enumerated
surface. A behavior that is not in the enumeration SHALL NOT be silently added
to the change later as a review correction; it is either a new slice or an
explicit accepted change to the plan.

#### Scenario: The error taxonomy is enumerated up front
- **WHEN** a change adds a read path that can fail with permission denied,
  unreadable state, malformed state, and missing state
- **THEN** the writer enumerates those cases and their required envelopes before
  writing the spec delta

#### Scenario: Cache and parity cases are enumerated up front
- **WHEN** a change caches a page result keyed by request parameters and exposes
  it through both an API and a CLI
- **THEN** the writer enumerates the cache-key collision cases and the API/CLI
  parity checks before writing

#### Scenario: An orthogonal enumeration proposes a split
- **WHEN** the enumerated surface combines two unrelated capabilities or requires
  independent deploy/rollback units
- **THEN** the writer returns a proposed split naming candidate child slugs and
  their owned surfaces before authoring

#### Scenario: The writer does not create child changes
- **WHEN** the writer proposes a split
- **THEN** it does not create the children, archive anything, or edit the plan;
  it returns the proposal for the orchestrator or operator decision

#### Scenario: Acceptance scenarios stay proportional
- **WHEN** a change has one cohesive concern and several supporting surfaces
- **THEN** the writer keeps the scenarios and tasks proportional to the accepted
  surface rather than splitting solely because of a count

#### Scenario: A review correction does not silently widen scope
- **WHEN** a behavior appears during review that the change did not enumerate or
  accept
- **THEN** the surface treats it as `adjacent_scope` or a proposed new slice, not
  as an implicit addition to the change

### Requirement: The reference documents fix while narrowing and no round caps

The plan-authoring reference and every adapter-facing plan-authoring surface
SHALL document the fix-while-narrowing convergence rule:

- fix only blocking `introduced_by_diff` findings;
- after the fix and a fresh review, continue only when the current blocking set
  is a proper subset of the previous set with named closure evidence;
- an empty set archives;
- no shrink, a new, renamed, split, or downgraded blocker, or work outside the
  accepted tier stops the cycle and reports the residual, evidence, and operator
  options;
- an operator may explicitly authorize more fix rounds for one change;
- there is no `cap_override`, no numeric review or dispatch cap, no
  unchanged-diff rule, and no corrective-budget inheritance;
- the only runaway guard is a genuine elapsed wall-clock deadline, independent
  of round and dispatch counts: the optional `BUDGET` invocation value, measured
  as elapsed execution time from the run's start or the harness's own deadline
  for the run and excluding human-wait duration, or an explicit plan wall-clock
  budget with the same meaning. A per-change timer, when one is recorded, uses
  the same execution-elapsed semantics for that change's dispatch intervals;
- an exceeded deadline stops the run and reports the residual work and operator
  options. It never imposes a round or dispatch cap, and the non-shrinking, new,
  renamed, split, or downgraded blocker rule still stops the cycle on its own.

The six-dispatch / two-cycle clean-node profile SHALL be reported as an
observation, never as a gate.

#### Scenario: A strict-subset shrink continues
- **WHEN** a fix closes one blocker and no new blocker appears, with closure
  evidence named
- **THEN** the reference allows another scoped fix

#### Scenario: A new blocker stops the cycle
- **WHEN** a fix clears one blocker but introduces a different blocker
- **THEN** the reference stops and reports the residual rather than continuing

#### Scenario: No unchanged-diff runaway guard exists
- **WHEN** the same diff identity recurs with an unchanged blocking set and no
  new evidence
- **THEN** no unchanged-diff rule ends the change; the fix-while-narrowing
  decision governs, and only an exceeded wall-clock deadline stops the run

#### Scenario: No round cap exists
- **WHEN** a run reaches any round or dispatch count
- **THEN** the reference has no `cap_override` and no numeric cap to exceed

### Requirement: The reference documents per-node tiers and stage parity

The plan-authoring reference SHALL document that plan acceptance defaults to
`poc`, that a node may override the plan default with `**Acceptance:**`, and that
`poc` and `phase` run the same stages and archive handoff. `release` adds release
qualification and a fresh read-only integration audit only.

#### Scenario: A poc node in a phase plan uses poc stages
- **WHEN** a `phase` plan contains a `**Acceptance:** poc` node
- **THEN** the node is reviewed and handed off at `poc` scope while the plan's
  phase gates still apply to the phase

#### Scenario: Release adds audit only
- **WHEN** a node is `release`
- **THEN** it adds qualification and a fresh integration audit, and no other tier
  dispatches a verification-only audit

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
