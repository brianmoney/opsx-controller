## Why

The shared plan-authoring reference now exists, but the surfaces a plain-chat
model actually reads still carry duplicated convention text and stale
workflow references. The three project guidance snippets, the OpenCode
`/opsx-plan` command, and the Claude `opsx-plan-author` agent predate the
reference and do not clearly state which work belongs to upstream OpenSpec
versus opsx-controller. Codex and the Claude plugin expose no plan-authoring
skill that defers to the reference.

## What Changes

- Rewrite the OpenCode, Claude Code, and Codex project guidance snippets around
  an explicit division of labor: author plans from the installed
  `plan-authoring.md` reference (or `/opsx-plan`), compile and run with the
  `opsx-plan` CLI, use upstream OpenSpec commands for per-change propose,
  apply, archive, and verify, and use `opsx-run` only for the supported manual
  single-change loop. The Codex snippet additionally states that plan-run is
  unsupported on that adapter.
- Slim the OpenCode `opsx-plan` command and the Claude Code `opsx-plan-author`
  agent to their invocation contracts, deferring the eleven-rule compile
  convention to the installed reference (project path first, global fallback).
- Add an `opsx-plan` skill for Codex CLI that reads the reference project-first
  with a global fallback and reports honestly when no compile adapter is
  configured.
- Package the `opsx-plan` skill for the Codex plugin and add it to
  `plugins/opsx-controller/` for Claude plugin parity.
- Extend installer tests to assert the Codex `opsx-plan` skill deploys
  globally, per project, and into the plugin bundle.

## Capabilities

### New Capabilities

<!-- none -->

### Modified Capabilities

- `plan-authoring-guidance`: adapter-facing plan-authoring surfaces now point
  at the installed reference and distinguish upstream per-change commands from
  controller plan-level commands.
- `claude-code-plan-authoring`: the Claude authoring agent and plugin package
  defer plan conventions to the shared reference and route per-change work to
  upstream OpenSpec.
- `codex-cli-adapter`: the Codex installer and plugin package the `opsx-plan`
  skill, which reads the shared reference and states that plan-run is
  unsupported.

## Impact

- Modified: `adapters/opencode/templates/project/AGENTS.snippet.md`,
  `adapters/claude-code/templates/project/CLAUDE.snippet.md`,
  `adapters/codex-cli/templates/project/AGENTS.snippet.md`,
  `adapters/opencode/commands/opsx-plan.md`,
  `adapters/claude-code/agents/opsx-plan-author.md`,
  `adapters/codex-cli/install.sh`,
  `plugins/opsx-controller/agents/opsx-plan-author.md`,
  `plugins/opsx-controller/skills/opsx-plan/SKILL.md`,
  `tests/installer/test_installers.py`.
- New: `adapters/codex-cli/skills/opsx-plan/SKILL.md`.
- No orchestrator runtime behavior change.
