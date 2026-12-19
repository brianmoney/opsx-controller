# Spec Delta

## MODIFIED Requirements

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
