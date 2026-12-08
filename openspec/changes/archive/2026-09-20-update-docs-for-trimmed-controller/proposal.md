## Why

The controller's execution model and command surface were trimmed to direct
dispatch only, one shared plan-authoring reference, and upstream OpenSpec for
per-change work — but the repository's documentation still describes removed or
superseded workflows. A reader following the docs can learn a deleted command,
a nonexistent manifest key, or an execution model that now fails closed.

## What Changes

- Update `README.md` so it describes the trimmed execution model and routes
  plan authoring to the reference instead of teaching removed surfaces.
- Update `orchestrator/README.md`: remove the legacy-drive and adapter-default
  invocation framing, state that direct dispatch is the only execution model
  and that a plan missing any stage invoke fails closed, state that Codex CLI
  plan-run is unsupported, and point plan-doc authoring at
  `core/plan-authoring.md`.
- Update `docs/adapters.md` (deployed-file lists and the Codex capability
  statement), `docs/opsx-plan-operator-workflow.md` (manifest schema tables and
  direct-dispatch prose), `docs/claude-code-parity.md`, and
  `core/model-efficiency-workflow.md` to match the reduced surface.
- Update `core/README.md` and any core contract doc that still references the
  legacy drive path.
- Drop the retired keys from `skills/opsx-plan-manifest/references/schema.md`
  and align `skills/opsx-controller/` (the npx package) and
  `plugins/opsx-controller/README.md` with plan-level orchestration plus
  deferral to upstream OpenSpec.
- Update the repo-root `AGENTS.md` project description and any surface
  mentions to the trimmed model.

No runtime behavior changes; this change only makes documentation describe the
behavior the earlier changes already shipped.

## Capabilities

### New Capabilities

<!-- none -->

### Modified Capabilities

- `plan-operator-cli`: operator-facing documentation is required to describe
  the direct-dispatch-only execution model, the fail-closed misconfiguration
  behavior, the unsupported Codex CLI plan-run status, and the absence of any
  documentation that teaches a deleted surface.
- `plan-authoring-guidance`: repository documentation that mentions plan
  authoring is required to point at the client-neutral `core/plan-authoring.md`
  reference rather than restating or omitting the convention.

## Impact

- Modified: `README.md`, `orchestrator/README.md`, `docs/adapters.md`,
  `docs/opsx-plan-operator-workflow.md`, `docs/claude-code-parity.md`,
  `core/README.md`, `core/model-efficiency-workflow.md`,
  `skills/opsx-controller/SKILL.md`, `skills/opsx-controller/README.md`,
  `skills/opsx-plan-manifest/references/schema.md`,
  `plugins/opsx-controller/README.md`, `AGENTS.md`.
- No orchestrator, adapter, or installer behavior change.
