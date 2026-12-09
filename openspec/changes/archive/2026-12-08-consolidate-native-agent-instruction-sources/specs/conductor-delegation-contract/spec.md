## MODIFIED Requirements

### Requirement: The conductor contract covers the two supported model-level routes

The conductor contract SHALL cover exactly two supported routes: a named
Markdown implementation plan, and a standalone already-authored change selected
by slug. Both SHALL be driven by `opsx-orchestrator`, one change at a time, in
dependency order for a plan.

The conductor's instruction body SHALL be authored once, client-neutrally, at
`core/phase-agents/orchestrator.md`, and SHALL be rendered to the OpenCode
conductor agent by `scripts/generate-phase-agents.py`. The conductor agent file
SHALL NOT be authored or edited by hand, and the conductor's frontmatter,
permissions, and tool identifiers SHALL live in that distribution's template
rather than in the canonical body. This clause records where the conductor body
lives; it states no conduct requirement of its own and changes none of the
obligations above.

The retired `/opsx-ship` per-change conductor SHALL NOT be a supported route and
SHALL NOT be restated as one by this capability. No conductor requirement here
SHALL describe, authorize, install, or require it. Per-change propose, apply,
archive, and verify work outside a plan run SHALL route to the upstream OpenSpec
commands and skills rather than to a controller-owned conductor.

#### Scenario: Only the two native routes are conductor routes

- **WHEN** an operator selects a model-level conductor route
- **THEN** the offered routes are a named Markdown plan and a standalone
  already-authored change, and no per-change `/opsx-ship` route is offered

#### Scenario: Per-change work routes upstream

- **WHEN** one change needs propose, apply, archive, or verify work outside a
  plan run
- **THEN** the instruction names the upstream OpenSpec commands and skills, and
  no conductor command is reached for that work

#### Scenario: The conductor body has one authored source

- **WHEN** a clause of the conductor's instruction body is changed
- **THEN** the change is made in `core/phase-agents/orchestrator.md` and reaches
  the installed conductor agent through regeneration, with no hand-edited agent
  file and no second copy of the clause in any adapter template
