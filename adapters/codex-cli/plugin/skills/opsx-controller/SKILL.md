---
name: opsx-controller
description:
  Guided plan-level orchestration for OpenSpec repositories. Use when a repo
  already uses OpenSpec and you want either the model-level `opsx-orchestrator`
  (a markdown plan or one already-authored change).
  Per-change propose, apply, archive, and verify work stays with upstream
  OpenSpec.
license: MIT
metadata:
  author: brianmoney
  version: '1.2.0'
---

# OpenSpec Controller Workflow

This skill packages the `opsx-controller` workflow in a self-contained format so
it can be installed with Vercel's `npx skill` flow.

## What To Read

Route by the mode you are actually using:

- **Model-level (`opsx-orchestrator`, OpenCode).** Give it a markdown
  implementation plan, or one already-authored change selected by
  `START_CHANGE` (or `CHANGE` with no `PLAN`), with no compiled manifest and no
  mandatory split. It runs four stages — author (named-plan only), implement,
  review, archive — dispatching a **fresh** reviewer each round and fixing while
  narrowing: it continues only while each round proves a stable-blocker
  proper-subset shrink with closure evidence, then archives. Authoring follows
  the shared client-neutral reference `core/plan-authoring.md` in the source
  repository; verify command forms against repository docs. It does not use the
  deterministic `STATE_FILE`, `max_rounds`, `no_progress_streak`, or
  `context_cache`, and it has no numeric corrective cap.
- Read `references/controller-contract.md`, `references/phase-protocol.md`, and
  `references/adapters.md` for the native orchestration and adapter contract.
  The retired deterministic state schema is not part of the supported workflow.

Per-change propose, apply, archive, and verify remain upstream OpenSpec work.

## Core Workflow

`opsx-controller` owns plan-level orchestration; per-change work belongs to
upstream OpenSpec.

**Model-level orchestration** (`opsx-orchestrator`, OpenCode):

1. Supply a markdown implementation plan, or one already-authored change via
   `START_CHANGE` (or `CHANGE` with no `PLAN`). No `opsx-plan compile` and no
   mandatory split are required for this mode.
2. It runs author (named-plan only), implement, review, and archive. A fresh
   reviewer reviews each round; a blocking `introduced_by_diff` finding earns a
   scoped fix, and the run continues only on a proven proper-subset shrink of
   stable blocker identities with closure evidence. Otherwise it stops and
   reports the residual blockers and operator options.
3. Plan authoring follows the shared client-neutral reference
   `core/plan-authoring.md` in the source repository.

**Per-change work (upstream OpenSpec):** for a single change, use the upstream
OpenSpec commands and skills for propose, apply, archive, and verify. That is
the only per-change route: no controller-owned conductor command exists, and a
standalone already-authored change is driven by the model-level
`opsx-orchestrator` agent with `START_CHANGE: <change-id>`. The controller does
not replace the upstream commands and does not own a per-change workflow.

## Adapter Guidance

This package is a guide and reference bundle.

- For OpenCode automation, use `adapters/opencode/install.sh` from the source repo.
- For Claude Code automation, use `adapters/claude-code/install.sh` from the source repo.
- For other coding clients, map the same controller contract onto client-native
  commands, skills, or agents.

Preserve human gates, authorized split boundaries, review evidence, and explicit archive scope in the native orchestrator workflow.
