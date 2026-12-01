---
name: opsx-controller
description:
  Guided plan-level orchestration for OpenSpec repositories. Use when a repo
  already uses OpenSpec and you want either the model-level `opsx-orchestrator`
  (a markdown plan or one already-authored change, with no compiled manifest) or
  the deterministic `opsx-plan`/`opsx-run` implement-review-archive loop.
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
- **Deterministic (`opsx-plan` / `opsx-run`).** `opsx-plan compile` turns a
  markdown plan into a runnable TOML dependency DAG; `opsx-plan run` (and
  `opsx-run <change-id>`) sequence changes through implement → review → archive
  with a strict review gate and durable per-change state. Read these references
  for that path:
  - `references/controller-contract.md` — deterministic controller contract
  - `references/state-schema.md` — per-change `STATE_FILE` compatibility
    snapshot
  - `references/phase-protocol.md` — deterministic phase handoff
  - `references/adapters.md` — adapter and dispatch matrix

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

**Deterministic orchestration** (`opsx-plan` / `opsx-run`):

1. Write a compilable markdown implementation plan following the shared
   client-neutral reference `core/plan-authoring.md`.
2. `opsx-plan compile` converts it into a runnable TOML dependency DAG.
3. `opsx-plan run` sequences changes through direct implement → review →
   archive dispatch, with durable per-change state and a strict review gate.
   A plan missing any of `implement_invoke`, `review_invoke`, or
   `archive_invoke` fails closed at load time — direct dispatch is the only
   execution model.

`opsx-run <change-id>` is the supported manual single-change loop; it is pinned
to the OpenCode adapter.

`/opsx-ship <change-id>` is the interactive, model-orchestrated path for one
already-authored change: it sequences author → implement → verify → review →
archive in a single invocation and mandates sub-agent delegation for every unit
of work. It owns no durable state and does not replace `opsx-plan` or
`opsx-run`, which remain the deterministic controller entrypoints. It is
installed and operational on OpenCode and Claude Code; the Codex CLI surface
fails closed as unsupported because that client cannot dispatch a separately
writable sub-agent beneath a read-only conductor.

**Per-change work (upstream OpenSpec):** for a single change, use the upstream
OpenSpec commands and skills for propose, apply, archive, and verify. The
controller does not replace them and does not own a per-change workflow.

## Adapter Guidance

This package is a guide and reference bundle.

- For OpenCode automation, use `adapters/opencode/install.sh` from the source repo.
- For Claude Code automation, use `adapters/claude-code/install.sh` from the source repo.
- For other coding clients, map the same controller contract onto client-native
  commands, skills, or agents.

For the deterministic path, keep the durable state contract, strict review gate,
and explicit archive scope intact. For the model-level path, keep the fresh
reviewer, the closure-evidence narrowing rule, and explicit archive scope
intact.
