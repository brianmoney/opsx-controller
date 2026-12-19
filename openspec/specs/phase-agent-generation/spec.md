# phase-agent-generation Specification

## Purpose
This capability constrains how the controller's phase-agent instruction bodies
are authored and generated: one canonical, client-neutral body per
controller-round phase and per native OpenCode role under `core/phase-agents/`,
client-specific surface confined to adapter templates, a deterministic stdlib
generator at `scripts/generate-phase-agents.py` that renders and drift-checks
the declared output set, and installers that deploy only the generated native
agent artifacts.

## Requirements

### Requirement: One canonical instruction body per phase

The repository SHALL maintain exactly one authored, client-neutral instruction
body per controller-round phase at `core/phase-agents/implementer.md`,
`core/phase-agents/reviewer.md`, and `core/phase-agents/archiver.md`. Each
such body SHALL contain the shared workflow, evidence-based completion and
accepted deferral policy, manual-task rule, phase classification rules, and
machine-readable final-response contract for that phase.

#### Scenario: Policy text exists once

- **WHEN** a shared implementer or reviewer policy clause is changed
- **THEN** only `core/phase-agents/<phase>.md` needs editing for the change to
  reach every adapter and plugin distribution

#### Scenario: Machine-readable contracts are preserved

- **WHEN** canonical bodies are extracted from the current agent sources
- **THEN** the implementer, reviewer, and archiver final-response JSON fields
  remain available to worker parsing exactly as specified by the phase protocol

### Requirement: Adapter templates carry only client-specific surface

Each distribution SHALL provide a template containing its client metadata,
wrapper format, and client-specific step text, with a single placeholder that
receives the canonical body at generation time. A client-specific lookup path,
tool identifier, agent file reference, or project-guidance filename SHALL
appear only in the template for the distribution that uses it, and SHALL NOT
appear in a canonical body.

#### Scenario: Client metadata survives generation

- **WHEN** the generator renders each adapter's agent files
- **THEN** the client-specific metadata is byte-preserved from the template and
  unresolved `{env:}` tokens are present for install-time substitution

#### Scenario: Client-specific steps stay out of the canonical body

- **WHEN** a client-only step such as the CLAUDE.md read requirement or the dsh
  role preamble is needed
- **THEN** it lives in that distribution's template and not in
  `core/phase-agents/`

#### Scenario: A distribution renders only the roles it has templates for

- **WHEN** the generator renders its output set
- **THEN** the OpenCode distribution renders the six native roles from their own
  templates, and no other distribution gains a native-role file or is asked for
  a template it does not have

### Requirement: Deterministic generation with generated-file markers

A stdlib generator at `scripts/generate-phase-agents.py` SHALL render every
distributed phase-agent file from the canonical bodies and adapter templates.
Generation SHALL be deterministic: identical inputs produce byte-identical
outputs, with no timestamps and stable ordering. Every generated output SHALL
begin with a header naming the generator and the canonical source and stating
that the file is generated rather than hand-edited.

#### Scenario: Regeneration is byte-identical

- **WHEN** the generator runs twice against unchanged sources
- **THEN** both runs produce identical bytes for every output

#### Scenario: Generated files are marked

- **WHEN** an editor opens a distributed agent file
- **THEN** the first lines identify it as generated from a canonical
  `core/phase-agents/` source

#### Scenario: The output set is phase agents only

- **WHEN** the generator renders its outputs
- **THEN** it produces exactly the twenty-four distributed phase-agent files, its
  check mode reports that set as up to date, and it produces no command or
  skill surface

### Requirement: Drift between sources and generated files fails checks

The generator SHALL support a check mode that exits non-zero and reports every
output that differs from its committed copy. The repository's test or CI
pipeline SHALL fail when generated files drift from the canonical bodies and
templates, covering all adapter agent files and plugin distribution copies,
including the archiver.

#### Scenario: Hand-editing a generated file fails the check

- **WHEN** a distributed agent file is edited without regenerating
- **THEN** the drift check reports that file and exits non-zero

#### Scenario: Every distribution is covered

- **WHEN** the drift check runs
- **THEN** it covers OpenCode, Claude Code, Codex CLI, and dsh agent files plus
  the Codex plugin and Claude plugin copies, including the archiver

### Requirement: Authored and generated files are documented

The repository documentation SHALL state which agent files are authored
canonical sources, which are generated outputs, and the command that
regenerates them. The documented generated surface SHALL be the twenty-four
distributed phase-agent outputs and their twenty-one `agent-templates/`
wrappers.

#### Scenario: A contributor finds the regeneration command

- **WHEN** a contributor looks for how to change implementer, reviewer,
  archiver, conductor, change-author, native reviewer, auditor, hygiene, or
  split-materializer instructions
- **THEN** the documentation points to the canonical body and the generator
  command rather than to individual adapter files

#### Scenario: The documented surface names no command family

- **WHEN** a contributor reads the generation section of the repository
  documentation
- **THEN** it names `core/phase-agents/`, the `agent-templates/` wrappers, and
  the generator command, and it names no command body, command-template
  directory, or generated command surface

### Requirement: Native role bodies have one authored source and preserve their content

The repository SHALL maintain exactly one authored, client-neutral instruction
body per native OpenCode role under `core/phase-agents/`: `orchestrator.md`,
`change-writer.md`, `review.md`, `integration-auditor.md`, `repo-hygiene.md`,
and `split-materializer.md`. Each body SHALL be the current native role text
moved below its frontmatter and rendered to that role's OpenCode agent file by
`scripts/generate-phase-agents.py`; the agent file SHALL NOT be authored or
edited by hand.

#### Scenario: A native role's text has one authored source

- **WHEN** a clause of the conductor, change-author, native review, audit,
  hygiene, or split-authority body is changed
- **THEN** only the matching `core/phase-agents/<role>.md` body is edited and
  the OpenCode agent file receives the change through regeneration

#### Scenario: Native role content is preserved

- **WHEN** a native role body is extracted and rendered
- **THEN** its text matches the prior agent body except for the authorized
  client-neutral restatements, and no behavioral instruction is added or removed

### Requirement: Installed generated artifacts are the eight native agents

The installers SHALL deploy the generated artifacts as follows. The OpenCode
adapter SHALL install the eight native agent files generated from
`core/phase-agents/`. The DSH installer SHALL install the generated OPSX mode
bundle containing all eight same-bodied presets plus the read-only explore
preset. Neither SHALL install the four supervised agent files, the retired
per-change conductor agent, or any retired role file.

#### Scenario: An OpenCode install deploys exactly the eight native agents

- **WHEN** an operator runs `bash adapters/opencode/install.sh --global`
- **THEN** the installed agents directory contains the eight native agent files
  and contains no `opsx-reviewer`, `opsx-supervisor`, `opsx-acceptance-reviewer`,
  `opsx-fixer`, or `opsx-verifier` file

#### Scenario: No other client installs an execution agent

- **WHEN** an operator runs the Claude Code, Codex CLI, or dsh installer,
  globally or into a project
- **THEN** none of them installs an OpenCode agent or role instruction file, the
  Claude install keeps only its `opsx-plan-author` agent, and the DSH install
  deploys only its generated OPSX mode bundle

#### Scenario: The DSH install deploys the mode bundle

- **WHEN** an operator runs `bash adapters/dsh/install.sh --global`
- **THEN** the dsh support directory contains the generated OPSX mode bundle and
  no role instruction file, supervised agent, or retired conductor agent

#### Scenario: The installed orchestrator grants no retired skill

- **WHEN** an operator reads the installed `opsx-orchestrator` agent file
- **THEN** its `skill` allow-list denies every skill by default, names no
  permission, and names no retired skill

#### Scenario: Generation still renders the full output set

- **WHEN** the generator's check mode runs after this change
- **THEN** it reports the OpenCode role outputs and DSH mode bundle files as up
  to date, and it renders no controller-round reviewer body and no plugin copy

#### Scenario: The controller-round reviewer is gone from source and output

- **WHEN** the repository is searched for a controller-round reviewer definition
- **THEN** no canonical body, template, generated copy, or generator entry for it
  exists, and `core/phase-agents/` holds only bodies the generator renders

### Requirement: Adapter and plugin instruction files are generated from the canonical body

The adapter and plugin instruction files for these phases SHALL NOT be
authored independently. A shared policy change SHALL require editing only the
canonical body for that phase, and every distribution that renders the phase
SHALL receive the change through generation.

#### Scenario: Only the canonical body is edited

- **WHEN** a shared policy clause changes for a controller-round phase
- **THEN** the canonical body for that phase is the only instruction file edited,
  and every distribution that renders the phase receives the change through
  generation

### Requirement: Role rendering is scoped to each distribution's templates

Each distribution SHALL render only the roles it provides templates for. The
OpenCode distribution SHALL render the eight native roles, and the DSH
distribution SHALL render the eight OPSX mode presets plus the read-only
explore preset from its own templates. A distribution SHALL NOT be required to
provide a template for a role it does not render.

#### Scenario: A distribution is not asked for a role it does not render

- **WHEN** the generator renders its output set
- **THEN** each distribution renders exactly the roles it provides templates for,
  and none is asked for a template for a role it does not render

### Requirement: Templates preserve each client's metadata and wrapper format

Templates SHALL preserve OpenCode frontmatter, permissions, and
`{env:OPSX_*_MODEL}`/`{env:OPSX_*_VARIANT}` tokens, and SHALL render the DSH
preset YAML with its `@deepseek-ai/dsh-agent-preset` declaration, personas, and
role tool rows. The DSH bundle's generated files SHALL carry the generator's
marker comment without altering the YAML or JavaScript semantics.

#### Scenario: Each client's wrapper format survives generation

- **WHEN** the generator renders an OpenCode agent file or DSH preset bundle
- **THEN** OpenCode metadata is byte-preserved, the DSH preset declaration keeps
  its YAML structure, and the DSH generated files are marked as generated

### Requirement: Rendered artifacts keep their installed file name and destination

For every rendered artifact the install inventory retains, the installed file
name and destination SHALL remain unchanged; whether a distribution installs a
given rendered artifact is stated by the installed generated-artifact
requirement, and this requirement neither adds nor removes an installed file.

#### Scenario: An installed rendered artifact keeps its name

- **WHEN** the install inventory retains a rendered artifact
- **THEN** its installed file name and destination are unchanged, and this
  requirement adds or removes no installed file

### Requirement: The generator's output set is the declared per-distribution role set

The generator SHALL select the role set per distribution rather than applying
one role list to every distribution. Its output set SHALL be the eight OpenCode
native agent files plus the generated DSH OPSX mode bundle and its support
files. It SHALL render no command, slash-command, or skill surface, and the
retired `/opsx-ship` command specifications SHALL NOT be part of its output set
or drift check.

#### Scenario: A role added to one distribution widens no other

- **WHEN** a role is added to one distribution's template set
- **THEN** only that distribution's output set gains the role, the count follows
  the declaration, and no command or skill surface is rendered

### Requirement: Documentation states that the native roles are generated, not hand-authored

The documentation SHALL state that the native conductor, change-author,
reviewer, auditor, hygiene, and split-materializer roles are generated from
`core/phase-agents/` bodies, and SHALL NOT describe those roles as
hand-authored, instruct a reader to port them to a canonical source, or
instruct a reader to edit an adapter agent file directly.

#### Scenario: The native roles are described as generated

- **WHEN** a contributor reads how a native role is authored
- **THEN** the documentation says it is generated from a `core/phase-agents/`
  body, does not call it hand-authored, and does not point at an adapter agent
  file to edit directly

### Requirement: Documentation names no command or skill surface as generated

The documentation SHALL NOT describe a command-surface family, a
`core/commands/` canonical body, or a `command-templates/` wrapper directory
as part of the generated surface, because the generator renders none.

#### Scenario: No command source is documented as generated

- **WHEN** a reader looks for the canonical source of a command
- **THEN** the documentation names no `core/commands/` body and no
  `command-templates/` wrapper, and states that the generator renders none

### Requirement: Native role bodies preserve their content and take on no shared phase requirements

This requirement records a source location and a generated inventory only. It
SHALL NOT add behavioral instruction to the six native bodies, and SHALL NOT
impose the shared workflow, manual-task, phase-classification, or
final-response content requirements above on them. Each native body SHALL
preserve its existing content except for the two client-neutral restatements
this change authorizes: the orchestrator deny-surface clause, and the
split-materializer `plan-authoring` lookup clause.

#### Scenario: A shared rule is not imposed on a native body

- **WHEN** a shared workflow, manual-task, phase-classification, or
  final-response rule changes
- **THEN** the six native bodies are unchanged, except for the two authorized
  client-neutral restatements

### Requirement: The controller-round reviewer body stays distinct from the native reviewer body

`core/phase-agents/reviewer.md` SHALL remain the instruction body for the
controller-round reviewer role, and it SHALL be distinct from
`core/phase-agents/review.md`, the instruction body for the native reviewer
role. Neither body SHALL be substituted for the other, and a distribution that
renders both roles SHALL render them from their own bodies.

#### Scenario: The reviewer and review bodies are not interchanged

- **WHEN** a distribution renders both the controller-round reviewer and the
  native reviewer roles
- **THEN** each is rendered from its own body, and neither body substitutes for
  the other

### Requirement: No non-OpenCode distribution installs a generated execution agent

No distribution SHALL install an OpenCode agent file other than the eight
OpenCode native roles. The Claude Code adapter SHALL install no generated
execution agent and keeps the authored `opsx-plan-author` agent. The Codex CLI
adapter SHALL install no generated `.toml` execution agent and the committed
plugin bundle SHALL carry no agent copy. The DSH adapter SHALL install no
role instruction file and installs its generated presets only as the mode
bundle.

#### Scenario: A non-OpenCode install writes no execution agent

- **WHEN** an operator runs the Claude Code, Codex CLI, or dsh installer
- **THEN** no OpenCode agent file, `.toml` agent, or role instruction file is
  written, the Claude install keeps only its `opsx-plan-author` agent, and the
  DSH install deploys only its generated mode bundle

### Requirement: The generated output set is exactly the OpenCode native role set

The generated output set SHALL consist of the eight OpenCode native role files
and the generated DSH OPSX mode bundle derived from the same canonical bodies.
There SHALL be no controller-round reviewer body, controller-round distribution
template, or plugin execution-agent distribution; the generator's `_SPECS`
declares the OpenCode and DSH distributions only. A role that a distribution
does not install SHALL not be rendered at all, rather than rendered and left
uninstalled.

#### Scenario: No controller-round or plugin agent copy is rendered

- **WHEN** the generator's declared output set is inspected
- **THEN** it declares only the OpenCode agent and DSH mode distributions, holds
  no controller-round reviewer body or template and no plugin execution-agent
  copy, and renders no role a distribution does not install

### Requirement: Generation renders and checks eight bodies, templates, and outputs

Generation SHALL render the eight canonical bodies through the OpenCode
templates to eight committed agent outputs and through the DSH distribution to
the committed OPSX mode bundle. The generator's drift check SHALL report every
committed output as up to date. Counts SHALL be derived from the declared
distribution and role set, not asserted as literals.

#### Scenario: The eight-output count follows the declaration

- **WHEN** a role is removed from the declared distribution and role set
- **THEN** the generator's up-to-date count follows the declaration rather than
  a literal eight that survives the removal

### Requirement: The installed orchestrator grants no retired skill

The template that renders the installed OpenCode orchestrator agent SHALL
grant no retired skill in the agent's `skill` allow-list. After this change
that allow-list SHALL deny every skill by default and SHALL name no
permission, and this change SHALL add no new skill permission.

#### Scenario: A retired skill is not granted

- **WHEN** an operator reads the template that renders the installed orchestrator
  agent
- **THEN** its `skill` allow-list names no permission and no retired skill, and
  this change adds none
