## MODIFIED Requirements

### Requirement: Archiver definitions stay consistent across adapters

Every installed `opsx-archiver` worker definition SHALL carry the same
change-directory staging rule, so no supported surface can archive successfully
while another leaves a dirty tree. After this change the OpenCode native agent is
the only installed execution archiver, so the definitions covered are:

- `adapters/opencode/agents/opsx-archiver.md`
- its template `adapters/opencode/agent-templates/opsx-archiver.md.tmpl`
- the canonical body `core/phase-agents/archiver.md` it is rendered from

The Claude Code, Codex CLI, plugin, and dsh archiver definitions are retired with
the controller-round distribution: this change deletes
`adapters/claude-code/agents/opsx-archiver.md`,
`adapters/codex-cli/agents/opsx-archiver.toml`,
`adapters/codex-cli/plugin/agents/opsx-archiver.toml`,
`plugins/opsx-controller/agents/opsx-archiver.md`, and
`adapters/dsh/agents/opsx-archiver.md` with their templates and generator entries.
No requirement SHALL oblige a retired copy to stay consistent, and the retained
OpenCode definition SHALL remain the single definition the others were checked
against.

#### Scenario: Every adapter archives with a clean tree

- **WHEN** a plan run archives a change through the `opencode` adapter
- **THEN** the resulting archive commit contains the change-directory deletion and
  the run can reach `status = done`

#### Scenario: No retired archiver definition remains to drift

- **WHEN** the repository is searched for an installed Claude Code, Codex CLI,
  plugin, or dsh archiver definition
- **THEN** none exists, and no requirement asks for parity with a definition that
  is not installed
