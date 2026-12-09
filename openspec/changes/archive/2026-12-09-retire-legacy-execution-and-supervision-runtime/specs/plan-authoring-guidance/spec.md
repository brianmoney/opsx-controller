## MODIFIED Requirements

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
