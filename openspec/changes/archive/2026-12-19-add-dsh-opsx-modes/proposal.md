# Proposal: add-dsh-opsx-modes

## Why

OpenCode is currently the only client where an operator can select
`opsx-orchestrator` and have it conduct a plan or an already-authored change.
DSH has no agent-selection flag or OpenCode-style agents; its equivalent is an
**agent preset**, shown as a mode in the session picker. Today the DSH adapter
is authoring-only, so a DSH user cannot select an "OPSX Orchestrator" mode and
drive a plan or change. The eight native role bodies are already canonical under
`core/phase-agents/`; DSH should receive those same roles as selectable presets
rather than a second set of instructions.

## What Changes

- Generate a DSH agent-preset bundle from the canonical
  `core/phase-agents/*.md` bodies, mounted as profile presets: a user-selectable
  **OPSX Orchestrator** mode, the seven worker roles (change-writer, review,
  integration-auditor, repo-hygiene, split-materializer, implementer, archiver),
  and a read-only `opsx-explore` scout whose canonical body is
  `core/phase-agents/explore.md` (a new body rendered only by the DSH
  distribution; OpenCode keeps its built-in explore scout).
- Give the OPSX Orchestrator preset read/search tools, a user-question tool, and
  delegation tools for the worker presets only; it receives no file-mutation or
  shell tool. Worker presets receive no delegation tools. Read-only roles omit
  mutation tools and use a bundled guard plugin to deny mutating shell commands
  that DSH's declarative preset configuration cannot express.
- Route each delegated worker preset through the existing
  `[adapters.dsh]` model configuration for `implementer`, `reviewer`,
  `archiver`, and `controller` roles, and render the resolved values into the
  generated bundle. The orchestrator's own session model remains the model the
  user selected in DSH.
- Extend `adapters/dsh/install.sh` to deploy and verify the generated bundle
  under the existing DSH support directory, alongside the support README and
  `plan-authoring.md`. The installer does not edit DSH profile files; the
  operator activates the deployed bundle through the documented DSH profile
  mechanism.
- Update adapter documentation so DSH is described as supporting plan-level
  execution through selectable modes, not as authoring-only.
- **BREAKING (for the prior adapter boundary):** DSH installs code and
  execution presets, not markdown-only guidance, and the DSH model-configuration
  surface now requires a splittable `provider/model` identifier for its
  install to succeed.

## Capabilities

### New Capabilities

- `dsh-opsx-modes`: The selectable DSH OPSX modes: preset identities and
  display names, delegation topology, per-role tool boundaries, model routing,
  generated-bundle activation, and operator-facing documentation.

### Modified Capabilities

- `phase-agent-generation`: The generator also renders the DSH preset bundle
  from the canonical role bodies, and the declared output set covers both
  OpenCode agents and DSH presets.
- `dsh-adapter`: The DSH installer deploys, removes, previews, and verifies the
  generated mode bundle in addition to authoring docs; it is no longer
  authoring-only.
- `shared-orchestrator-installation`: The dsh install is no longer the exception
  that deploys only documentation; it now deploys the generated preset bundle
  while still deploying no shared validator.
- `universal-installer`: The dsh subtree carries the mode bundle and no
  validator; the global/project inventory descriptions change accordingly.
- `archive-commit-hygiene`: The DSH archiver preset is an installed archiver
  definition alongside the OpenCode agent, and both are generated from the same
  canonical archiver body.
- `conductor-delegation-contract`: The conductor body is rendered to the DSH
  OPSX Orchestrator preset as well as the OpenCode conductor agent, with DSH
  delegation expressed through fixed-preset `subagent` tool instances.
- `reviewer-corrective-handoff`: The native reviewer body is rendered to the
  DSH reviewer preset as well as the OpenCode reviewer agent.

## Impact

- **Generator and templates:** `scripts/generate-phase-agents.py`,
  `adapters/dsh/` templates and generated bundle files.
- **Installer:** `adapters/dsh/install.sh`, retained/retired attribution
  handling for the generated bundle, and model resolution already invoked by the
  DSH installer.
- **Docs and guidance:** `docs/adapters.md`, `README.md`, `AGENTS.md`,
  `core/plan-authoring.md`, and `adapters/dsh/support/opsx-controller-state-README.md`.
- **Tests:** generator drift and inventory tests, DSH installer tests, DSH mode
  artifact tests, and updated single-archiver/inventory assertions.
- **Compatibility:** existing OpenCode behavior is unchanged; DSH users gain an
  opt-in selected mode.
