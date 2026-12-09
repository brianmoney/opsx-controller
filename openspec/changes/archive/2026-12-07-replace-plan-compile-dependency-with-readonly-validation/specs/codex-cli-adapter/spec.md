## MODIFIED Requirements

### Requirement: Install script

The adapter SHALL provide an install script at `install.sh` supporting three
modes:
- `--global`: removes any previously deployed `opsx-drive` skill directory,
  then copies the `opsx-plan` skill, supported skills, agents, and support
  files to the global Codex locations.
- `--project <path>`: removes any previously deployed `opsx-drive` skill
  directory, then copies the `opsx-plan` skill, supported skills, agents, and
  support files to the project Codex locations and creates or updates
  `.codex/.gitignore` to ignore `opsx-controller/*.json`.
- `--plugin`: removes any stale `opsx-drive` skill from a regenerated plugin
  bundle, then creates a plugin bundle directory structure with
  `.codex-plugin/plugin.json` and copies the `opsx-plan` skill, supported
  agents, and skills without an `opsx-drive` path.

The installed Codex plan-authoring skill SHALL read
`plan-authoring.md` from the project controller support directory first and
the global controller support directory second. It SHALL state that Codex
plan-run is unsupported, direct per-change propose, apply, archive, and verify
work to upstream OpenSpec, and direct its structural self-check at the read-only
validator — `opsx-validate <doc>` when the entry point resolves on `PATH`,
otherwise `scripts/opsx-validate <doc>` from a repository checkout — rather than
at a compile adapter.

The install script SHALL fail with a usage message when no valid mode is
provided.

#### Scenario: Global install includes plan authoring

- **WHEN** a user runs `bash install.sh --global` from the adapter directory
- **THEN** any previously deployed `$HOME/.agents/skills/opsx-drive/`
  directory is removed, the installed Codex support files include the
  `opsx-plan` skill, and the shared plan-authoring reference path is
  discoverable

#### Scenario: Project install includes plan authoring

- **WHEN** a user runs `bash install.sh --project /path/to/project`
- **THEN** any previously deployed
  `/path/to/project/.agents/skills/opsx-drive/` directory is removed, and the
  project receives the `opsx-plan` skill and support files that make the
  project-level reference the first lookup location

#### Scenario: Plugin install packages plan authoring

- **WHEN** a user runs `bash install.sh --plugin`
- **THEN** the self-contained plugin includes the `opsx-plan` skill, contains
  no `opsx-drive` path, and no plan-run entrypoint is advertised for Codex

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
