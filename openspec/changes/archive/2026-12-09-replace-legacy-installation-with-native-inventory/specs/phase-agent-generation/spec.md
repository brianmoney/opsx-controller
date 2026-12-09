## ADDED Requirements

### Requirement: Installed generated artifacts are the eight native agents

The installers SHALL deploy the generated agent artifacts as follows, and no
distribution SHALL install an execution agent other than the OpenCode native
roles:

- The OpenCode adapter SHALL install the eight native agent files generated from
  `core/phase-agents/`: `opsx-orchestrator`, `opsx-change-writer`, `opsx-review`,
  `opsx-integration-auditor`, `opsx-repo-hygiene`, `opsx-split-materializer`,
  `opsx-implementer`, and `opsx-archiver`.
- The OpenCode adapter SHALL NOT install the generated controller-round
  `opsx-reviewer` agent file, the four supervised agent files, or the retired
  per-change conductor agent.
- The Claude Code adapter SHALL install no generated execution agent; it keeps
  the authored `opsx-plan-author` authoring agent.
- The Codex CLI adapter SHALL install no generated `.toml` execution agent and
  SHALL write none: the committed plugin bundle keeps the generated
  `agents/*.toml` copies the generator still renders until
  `retire-legacy-execution-and-supervision-runtime` removes them.
- The dsh adapter SHALL install no generated role instruction file.

Generation SHALL continue to render every output its current role set declares,
including the controller-round reviewer and the plugin copies; narrowing that
output set is not part of the installed inventory. An artifact a distribution
stops installing therefore keeps its generated repository copy while being
absent from that distribution's installed tree.

The template that renders the installed OpenCode orchestrator agent SHALL grant
no retired skill in the agent's `skill` allow-list. After this change that
allow-list SHALL deny every skill by default and SHALL name no permission, and
this change SHALL add no new skill permission.

#### Scenario: An OpenCode install deploys exactly the eight native agents

- **WHEN** an operator runs `bash adapters/opencode/install.sh --global`
- **THEN** the installed agents directory contains the eight native agent files
  and contains no `opsx-reviewer`, `opsx-supervisor`, `opsx-acceptance-reviewer`,
  `opsx-fixer`, or `opsx-verifier` file

#### Scenario: No other client installs an execution agent

- **WHEN** an operator runs the Claude Code, Codex CLI, or dsh installer,
  globally or into a project
- **THEN** none of them installs an implementer, reviewer, or archiver execution
  agent file, and the Claude install keeps only its `opsx-plan-author` agent

#### Scenario: The installed orchestrator grants no retired skill

- **WHEN** an operator reads the installed `opsx-orchestrator` agent file
- **THEN** its `skill` allow-list denies every skill by default, names no
  permission, and names no retired skill

#### Scenario: Generation still renders the full output set

- **WHEN** the generator's check mode runs after this change
- **THEN** it reports the twenty-four distributed phase-agent files as up to
  date, including the controller-round reviewer and the plugin copies it renders

## MODIFIED Requirements

### Requirement: Adapter templates carry only client-specific surface

Each distribution SHALL provide a template containing its client metadata,
wrapper format, and client-specific step text, with a single placeholder that
receives the canonical body at generation time.

Each distribution SHALL render only the roles it provides templates for. The
five non-OpenCode template families SHALL render the three controller-round
phases, and the OpenCode family SHALL render those three plus the six native
roles. A distribution SHALL NOT be required to provide a template for a role it
does not render.

Templates SHALL preserve: OpenCode frontmatter, permissions, and
`{env:OPSX_*_MODEL}`/`{env:OPSX_*_VARIANT}` tokens; Claude Code `tools`,
`model: inherit`, and `effort`; Codex CLI `sandbox_mode`, model, and
`model_reasoning_effort` with the body in `developer_instructions`; and the dsh
preamble with no frontmatter. For every rendered artifact the install inventory
retains, the installed file name and destination SHALL remain unchanged;
whether a distribution installs a given rendered artifact is stated by the
installed generated-artifact requirement, and this requirement neither adds nor
removes an installed file.

A client-specific lookup path, tool identifier, agent file reference, or
project-guidance filename SHALL appear only in the template for the distribution
that uses it, and SHALL NOT appear in a canonical body.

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
