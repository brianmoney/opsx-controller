# Spec Delta

## MODIFIED Requirements

### Requirement: Archiver definitions stay consistent across adapters

Every installed `opsx-archiver` definition SHALL carry the same
change-directory staging rule, so no supported surface can archive while
another leaves a dirty tree. The installed execution archiver definitions are
the OpenCode native agent (`adapters/opencode/agents/opsx-archiver.md`, rendered
from its template and the canonical body `core/phase-agents/archiver.md`) and
the DSH `opsx-archiver` preset generated into the OPSX mode bundle from that
same canonical body.

#### Scenario: Every adapter archives with a clean tree

- **WHEN** a plan run archives a change through the `opencode` adapter or the
  DSH `opsx-archiver` preset
- **THEN** the resulting archive commit contains the change-directory deletion and
  the run can reach `status = done`

#### Scenario: No retired archiver definition remains to drift

- **WHEN** the repository is searched for an installed Claude Code, Codex CLI,
  or plugin archiver definition
- **THEN** none exists, and no requirement asks for parity with a definition that
  is not installed

### Requirement: Retired archiver definitions carry no consistency obligation

No requirement SHALL impose a consistency duty on the retired Claude Code,
Codex CLI, plugin, or dsh `opsx-archiver` role-file definitions. The generated
DSH mode-bundle archiver preset is not a retired copy and is owned by
`dsh-opsx-modes`.

#### Scenario: No retired archiver definition regains a consistency duty
- **WHEN** the five retired archiver definitions are checked against the requirement set
- **THEN** none carries a consistency obligation, because no requirement obliges a retired copy to
  stay consistent

### Requirement: The retained OpenCode definition is the single archiver definition

The retained OpenCode `opsx-archiver` agent definition SHALL remain the single
OpenCode archiver agent definition this repository installs. The DSH
`opsx-archiver` preset is generated from the same canonical
`core/phase-agents/archiver.md` body and is not a hand-authored second
definition.

#### Scenario: A reinstated archiver definition is not a second reference
- **WHEN** a later change adds a Claude Code, Codex CLI, or plugin archiver definition beside
  the OpenCode one
- **THEN** the OpenCode definition remains the single OpenCode archiver agent definition this
  repository installs, and the added file is not a second reference definition
