## MODIFIED Requirements

### Requirement: Installed generated artifacts are the eight native agents

The installers SHALL deploy the generated agent artifacts as follows, and no
distribution SHALL install an execution agent other than the OpenCode native
roles:

- The OpenCode adapter SHALL install the eight native agent files generated from
  `core/phase-agents/`: `opsx-orchestrator`, `opsx-change-writer`, `opsx-review`,
  `opsx-integration-auditor`, `opsx-repo-hygiene`, `opsx-split-materializer`,
  `opsx-implementer`, and `opsx-archiver`.
- The OpenCode adapter SHALL NOT install the four supervised agent files or the
  retired per-change conductor agent.
- The Claude Code adapter SHALL install no generated execution agent; it keeps
  the authored `opsx-plan-author` authoring agent.
- The Codex CLI adapter SHALL install no generated `.toml` execution agent and
  SHALL write none, and the committed plugin bundle SHALL carry no agent copy.
- The dsh adapter SHALL install no generated role instruction file.

The generated output set SHALL be exactly the OpenCode native role set. There
SHALL be no controller-round reviewer body, no controller-round distribution
template, and no plugin execution-agent distribution: the canonical body, its
templates, and its generated copies are deleted, and the generator's `_SPECS`
declares the OpenCode distribution only. A role that a distribution does not
install SHALL therefore not be rendered at all, rather than rendered and left
uninstalled.

Generation SHALL render exactly eight canonical bodies through eight templates
to eight committed outputs, and the generator's drift check SHALL report those
eight outputs as up to date. The count SHALL be derived from the declared
distribution and role set, not asserted as a literal that survives a role
removal.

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
- **THEN** it reports eight distributed phase-agent files as up to date — the
  declared output set is exactly the OpenCode native roles, and it renders no
  controller-round reviewer body and no plugin copy

#### Scenario: The controller-round reviewer is gone from source and output

- **WHEN** the repository is searched for a controller-round reviewer definition
- **THEN** no canonical body, template, generated copy, or generator entry for it
  exists, and `core/phase-agents/` holds only bodies the generator renders
