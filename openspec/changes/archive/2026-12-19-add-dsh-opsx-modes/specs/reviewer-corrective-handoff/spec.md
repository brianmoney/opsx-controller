# Spec Delta

## MODIFIED Requirements

### Requirement: The native reviewer body has one authored source

The native reviewer's instruction body SHALL be authored once, client-neutrally,
at `core/phase-agents/review.md`, and SHALL be rendered by
`scripts/generate-phase-agents.py` to the OpenCode reviewer agent and to the DSH
`opsx-review` mode preset. It is distinct from `core/phase-agents/reviewer.md`,
which is the instruction body for the controller-round reviewer role; neither
body SHALL be substituted for the other, and neither rendered reviewer preset
SHALL be authored or edited by hand.

#### Scenario: The controller-round body is not the native body
- **WHEN** a reviewer instruction is needed for the native reviewer agent or
  the DSH reviewer preset
- **THEN** it comes from `core/phase-agents/review.md` and never from the
  controller-round `reviewer.md`
