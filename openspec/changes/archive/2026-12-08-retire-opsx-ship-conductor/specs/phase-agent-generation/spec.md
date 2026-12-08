## MODIFIED Requirements

### Requirement: Deterministic generation with generated-file markers

A stdlib generator at `scripts/generate-phase-agents.py` SHALL render every
distributed phase-agent file from the canonical bodies and adapter templates.
Generation SHALL be deterministic: identical inputs produce byte-identical
outputs, with no timestamps and stable ordering.

The generator's output set SHALL be exactly the distributed phase-agent files:
eighteen outputs, six distributions times three phases. The generator SHALL
render no command, slash-command, skill, or other surface family, and the
retired `/opsx-ship` command specifications SHALL NOT be part of its output set
or of its drift check.

Every generated output SHALL begin with a header naming the generator and the
canonical source and stating that the file is generated rather than
hand-edited.

#### Scenario: Regeneration is byte-identical

- **WHEN** the generator runs twice against unchanged sources
- **THEN** both runs produce identical bytes for every output

#### Scenario: Generated files are marked

- **WHEN** an editor opens a distributed agent file
- **THEN** the first lines identify it as generated from a canonical
  `core/phase-agents/` source

#### Scenario: The output set is phase agents only

- **WHEN** the generator renders its outputs
- **THEN** it produces exactly the eighteen distributed phase-agent files, its
  check mode reports that count as up to date, and it produces no command or
  skill surface

### Requirement: Authored and generated files are documented

The repository documentation SHALL state which phase-agent files are authored
canonical sources, which are generated outputs, and the command that regenerates
them. The documented generated surface SHALL be the eighteen distributed
phase-agent outputs and their `agent-templates/` wrappers.

The documentation SHALL NOT describe a command-surface family, a
`core/commands/` canonical body, or a `command-templates/` wrapper directory as
part of the generated surface, because the generator renders none.

#### Scenario: A contributor finds the regeneration command

- **WHEN** a contributor looks for how to change implementer, reviewer, or
  archiver instructions
- **THEN** the documentation points to the canonical body and the generator
  command rather than to individual adapter files

#### Scenario: The documented surface names no command family

- **WHEN** a contributor reads the generation section of the repository
  documentation
- **THEN** it names `core/phase-agents/`, the `agent-templates/` wrappers, and
  the generator command, and it names no command body, command-template
  directory, or generated command surface
