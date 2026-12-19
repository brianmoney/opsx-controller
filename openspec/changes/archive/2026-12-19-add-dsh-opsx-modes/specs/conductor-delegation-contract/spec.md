# Spec Delta

## MODIFIED Requirements

### Requirement: The conductor's instruction body has one authored source

The conductor's instruction body SHALL be authored once, client-neutrally, at
`core/phase-agents/orchestrator.md`, and SHALL be rendered by
`scripts/generate-phase-agents.py` to the OpenCode conductor agent and to the
DSH `opsx-orchestrator` mode preset. The agent file and preset SHALL NOT be
hand-edited, and the frontmatter, permissions, tool identifiers, and DSH
delegation rows SHALL live in that distribution's template, not the canonical
body.

#### Scenario: A hand-edited conductor agent is not authoritative

- **WHEN** the installed OpenCode conductor agent file or the generated DSH
  conductor preset persona differs from its generated rendering
- **THEN** the difference is drift resolved by regenerating from
  `core/phase-agents/orchestrator.md`, not by editing the installed file
