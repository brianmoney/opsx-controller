## Purpose

Define the Codex CLI adapter that packages the OpenSpec controller workflow for
Codex, providing the skill entrypoint, phase agents, and installer that drive a
single change through the implement, review, and archive loop.

## Requirements

### Requirement: Install script

The adapter SHALL provide an install script at `install.sh` supporting
`--global`, `--project <path>`, and `--plugin`, with `--verify` and `--dry-run`
modifiers that apply to the selected mode. `--global` and `--project` remove a
previously deployed `opsx-drive` skill directory before copying the retained
artifacts to that scope's Codex locations; `--project` also creates or updates
`.codex/.gitignore` to ignore `opsx-controller/*.json`. With no valid mode it SHALL
fail with a usage message.

#### Scenario: Global install includes plan authoring

- **WHEN** a user runs `bash install.sh --global` from the adapter directory
- **THEN** any previously deployed `$HOME/.agents/skills/opsx-drive/`
  directory is removed, the installed Codex support files include the
  `opsx-plan` and `opsx-controller` skills, and the shared plan-authoring
  reference path is discoverable

#### Scenario: Global install installs no execution agent

- **WHEN** a user runs `bash install.sh --global` from the adapter directory
- **THEN** no `opsx-implementer`, `opsx-reviewer`, or `opsx-archiver` agent file
  is written to `~/.codex/agents`, and the installed skill set is exactly
  `opsx-plan` and `opsx-controller`

#### Scenario: Project install includes plan authoring

- **WHEN** a user runs `bash install.sh --project /path/to/project`
- **THEN** any previously deployed
  `/path/to/project/.agents/skills/opsx-drive/` directory is removed, and the
  project receives the retained skills and support files that make the
  project-level reference the first lookup location

#### Scenario: Plugin install packages plan authoring

- **WHEN** a user runs `bash install.sh --plugin`
- **THEN** the self-contained plugin includes the `opsx-plan` and
  `opsx-controller` skills, contains no `opsx-drive` path, and no plan-run
  entrypoint is advertised for Codex

#### Scenario: Plugin regeneration removes a retired skill copy

- **WHEN** a user runs `bash install.sh --plugin` on a bundle that still carries
  an `opsx-plan-manifest`, `opsx-plan-ops`, or `opsx-supervision` skill copy
- **THEN** the regenerated bundle contains those skills no more and still
  contains the two retained authoring skills

#### Scenario: A retired execution agent is reported and kept when it is not attributable

- **WHEN** a `~/.codex/agents` agent file differs from the adapter source and
  carries no generated marker
- **THEN** the installer reports that path as unattributed and leaves it on disk

#### Scenario: No validator entry point is resolvable

- **WHEN** the Codex plan-authoring skill can resolve neither `opsx-validate`
  nor `scripts/opsx-validate`
- **THEN** it reports that the Markdown plan was authored but not validated and
  names the missing entry point

#### Scenario: No compile adapter is configured

- **WHEN** the Codex plan-authoring skill authors and self-checks a document with
  no compile adapter and no controller model configured
- **THEN** it runs the read-only validator, reports no missing compile
  prerequisite, and directs plan execution and change work to the surfaces named
  above

#### Scenario: No mode specified

- **WHEN** a user runs `bash install.sh` with no arguments
- **THEN** the script prints a usage message and exits with non-zero code

### Requirement: Plugin manifest for marketplace distribution

The adapter SHALL provide a plugin manifest at `plugin/.codex-plugin/plugin.json`
conforming to the Codex plugin specification with `name`, `version`, `description`,
`author`, `skills` pointing to `./skills/`, and `interface` carrying `displayName`,
`shortDescription`, `category`, and `capabilities`. The manifest SHALL NOT register
or describe `opsx-drive`.

#### Scenario: Plugin manifest is valid

- **WHEN** Codex loads the plugin manifest
- **THEN** no `opsx-drive` skill is registered or discoverable in the Codex
  plugin/skill browser

#### Scenario: The regenerated bundle declares authoring skills only

- **WHEN** `bash install.sh --plugin` regenerates the bundle and Codex reads the
  manifest's `./skills/` directory
- **THEN** the discoverable skills are `opsx-plan` and `opsx-controller` and no
  `opsx-plan-manifest`, `opsx-plan-ops`, `opsx-supervision`, or `opsx-ship` skill
  is discoverable

### Requirement: The `--plugin` mode builds a bundle without an `opsx-drive` path

The `--plugin` mode SHALL remove any stale `opsx-drive` skill from a regenerated
plugin bundle, then create a plugin bundle directory structure with
`.codex-plugin/plugin.json` and the two retained authoring skills without an
`opsx-drive` path.

#### Scenario: A stale skill copy does not survive regeneration

- **WHEN** a user runs `bash install.sh --plugin` on a bundle directory that still
  carries an `opsx-drive` skill path
- **THEN** the regenerated bundle directory carries the plugin manifest and the two
  retained authoring skills, and no `opsx-drive` path survives

### Requirement: The verification and preview modifiers write nothing

The `--verify` and `--dry-run` modifiers of the install script SHALL write nothing:
`--verify` asserts that the retained Codex inventory is present and the retired
inventory absent, and `--dry-run` reports what would be installed and removed.

#### Scenario: A verifying run leaves the installed tree unchanged

- **WHEN** a user runs `bash install.sh --global --verify` on an installed tree
- **THEN** the run reports the retained and retired inventory state and no file or
  directory in the tree is created, modified, or deleted

### Requirement: The retained Codex inventory is exactly the authoring surface

The retained Codex installed inventory SHALL be exactly: the authoring `opsx-plan`
skill, the `opsx-controller` skill, the state support README, the
`plan-authoring.md` reference, and the shared validator pair. The installer SHALL
NOT install a Codex execution agent, a controller-round implementer, reviewer, or
archiver `.toml` agent, a plugin execution agent copy, or the `opsx-plan-manifest`,
`opsx-plan-ops`, or `opsx-supervision` skill.

#### Scenario: An install adds no retired skill to an existing tree

- **WHEN** a user runs `bash install.sh --global` over a tree that already carries
  an `opsx-plan-manifest`, `opsx-plan-ops`, or `opsx-supervision` skill directory
- **THEN** the install deploys exactly the five retained artifacts and writes no
  execution agent, no `.toml` role agent, and none of those three skills

### Requirement: A retired Codex artifact is removed only when it is attributable

A retired Codex artifact that a previous install deployed SHALL be removed when it
is attributable to OPSX, and reported and left in place when it is not.

#### Scenario: A foreign agent file survives an install

- **WHEN** a previous install left a Codex agent file that the current adapter source
  does not produce and that carries no generated marker
- **THEN** the installer removes no file at that path and reports the path instead

### Requirement: The installed Codex authoring skill defers plan execution upstream

The installed Codex plan-authoring skill SHALL read `plan-authoring.md` from the
project controller support directory first and the global controller support
directory second. It SHALL state that Codex plan-run is unsupported, and direct
per-change propose, apply, archive, and verify work to upstream OpenSpec.

#### Scenario: Plan execution is not offered as a Codex surface

- **WHEN** an operator reads the installed Codex plan-authoring skill
- **THEN** it names no Codex plan-run command and routes per-change propose, apply,
  archive, and verify work to the upstream OpenSpec commands

### Requirement: The installed Codex authoring skill self-checks with the read-only validator

The installed Codex plan-authoring skill SHALL direct its structural self-check at
the read-only validator — `opsx-validate <doc>` when the entry point resolves on
`PATH`, otherwise `scripts/opsx-validate <doc>` from a repository checkout — rather
than at a compile adapter.

#### Scenario: The repository fallback self-check runs without an installed entry point

- **WHEN** no `opsx-validate` entry point resolves on `PATH` and the operator works
  in a repository checkout
- **THEN** the skill's structural self-check runs `scripts/opsx-validate <doc>` and
  names no compile adapter

### Requirement: The declared Codex plugin bundle carries only authoring skills

The declared Codex plugin bundle surface SHALL be authoring-only: the `./skills/`
directory a regenerated bundle ships SHALL contain the `opsx-plan` and
`opsx-controller` skills and no retired or execution surface, and regenerating the
bundle SHALL NOT write a Codex execution agent into it.

#### Scenario: Regeneration writes no execution agent into the bundle

- **WHEN** `bash install.sh --plugin` regenerates the bundle and its `./skills/`
  directory is read
- **THEN** the bundle holds the two retained authoring skills and no execution agent
  or `.toml` role agent file
