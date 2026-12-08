## Why

opsx-controller grew a parallel command surface that duplicated or predated the
direct-dispatch execution model and upstream OpenSpec's per-change commands.
Deprecated and superseded entrypoints (`/opsx-author`, `/opsx-review`,
`/opsx-verify-auto`, `/opsx-archive-no-prompt`, `/opsx-drive`, and the nested
`opsx-controller` agent, plus the per-adapter drive skills) still ship in
adapters and plugin bundles, so operators and plain-chat models see two ways to
do the same work and cannot tell which is supported. The durable specs still
describe some of these surfaces as available, contradicting the removal.

## What Changes

- Delete the deprecated OpenCode command surfaces `opsx-author.md`,
  `opsx-archive-no-prompt.md`, `opsx-verify-auto.md`, `opsx-review.md`, and
  `opsx-drive.md`, and the nested `adapters/opencode/agents/opsx-controller.md`.
- Delete the `opsx-drive` skill from the Claude Code adapter, the Codex CLI
  adapter, and the shared `plugins/opsx-controller/` bundle, including the
  Codex plugin-packaging path in `adapters/codex-cli/install.sh`.
- Add a stale-surface cleanup step to all three installers so reinstalling
  removes previously deployed copies from global and project roots, and from
  generated plugin bundles.
- Remove the orchestrator tests that pinned the deleted surfaces and update the
  installer tests that assert the removal.
- **BREAKING**: remove the stale spec requirement that the manual
  `/opsx-drive <change-id>` controller surface remains available; the supported
  single-change entrypoint is `opsx-run`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `plan-driven-opencode-execution`: Remove the requirement that the manual
  `/opsx-drive <change-id>` controller surface remains available; with the
  command deleted, `opsx-run` is the only supported single-change entrypoint.
- `plan-driven-claude-code-execution`: Extend the installation-exclusion
  requirement to cover the Claude plugin bundle, so no packaged
  `opsx-drive` skill ships alongside the installed adapter.
- `codex-cli-adapter`: State the stale-surface removal contract for the Codex
  installer explicitly: global, project, and plugin modes remove any previously
  deployed `opsx-drive` skill before installing supported surfaces.

## Impact

- Adapters: `adapters/opencode/commands/`, `adapters/opencode/agents/`,
  `adapters/claude-code/skills/`, `adapters/codex-cli/skills/`,
  `plugins/opsx-controller/skills/`, and all three `install.sh` scripts.
- Tests: `tests/orchestrator/test_opsx_plan.py`,
  `tests/installer/test_installers.py`.
- Specs: `openspec/specs/plan-driven-opencode-execution/spec.md`,
  `openspec/specs/plan-driven-claude-code-execution/spec.md`,
  `openspec/specs/codex-cli-adapter/spec.md`.
- No change to worker agents (`opsx-implementer`, `opsx-reviewer`,
  `opsx-archiver`), to `opsx-run` behavior, or to the vendored upstream
  `.claude/skills/openspec-*` skills.
