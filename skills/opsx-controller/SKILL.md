---
name: opsx-controller
description: Plan-level OpenSpec conduction through opsx-orchestrator, with per-change work delegated to upstream OpenSpec commands and skills.
license: MIT
metadata:
  author: brianmoney
  version: '1.2.0'
---

# OpenSpec Controller Workflow

This skill documents the native plan-level route and upstream per-change workflow.

## What To Read

Use `opsx-orchestrator` as the sole execution authority. Its two native modes
are a named Markdown plan conducted change by change, or an already-authored
standalone change selected with `START_CHANGE: <slug>` (or `CHANGE` with no
`PLAN`). `PLAN` plus `START_CHANGE` fails closed. Plans follow
`core/plan-authoring.md`. Per-change
propose, apply, archive, and verify work uses upstream OpenSpec commands and
skills. Use `opsx-validate` for read-only plan validation.

## Core Workflow

1. Provide a markdown plan or select an already-authored change for
   `opsx-orchestrator`.
2. The orchestrator conducts authorized plan-level work through implementation,
   review, and archive while preserving human gates and explicit scope.
3. Use upstream OpenSpec commands and skills for per-change propose, apply,
   archive, and verify.
4. Use `opsx-validate` to validate plan structure.

## Adapter Guidance

This package is a guide and reference bundle. Use the appropriate adapter
installer from the source repository. Client integrations should map the same
native orchestrator and upstream OpenSpec workflow to their client-native
commands, skills, or agents.

OpenCode and DSH execute through `opsx-orchestrator`: OpenCode uses its native
agent, and DSH selects the generated `OPSX Orchestrator` mode preset from its
`opsx-modes/` bundle. DSH also installs the `/opsx-plan` user skill alongside
this skill in its DSH skill root.
Claude Code and Codex CLI are authoring only. See `docs/adapters.md` for the
adapter boundary, DSH activation, model configuration, and installer cleanup
details.
