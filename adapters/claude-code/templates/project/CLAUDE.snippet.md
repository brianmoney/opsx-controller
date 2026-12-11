## OpenSpec Controller Workflow

The shared plan-authoring reference is the single source of truth for
compilable plan documents. Read it first when you need the full machine-read
convention: `.claude/opsx-controller/plan-authoring.md` (project-first)
or `~/.claude/opsx-controller/plan-authoring.md` (global fallback).

### Upstream OpenSpec (per-change)

Upstream OpenSpec provides per-change commands:

- `/openspec-propose` — propose requirements and spec deltas for one change
- `/openspec-apply-change` — implement a single accepted change
- `/openspec-archive-change` — archive a completed change

These operate on individual OpenSpec change artifacts.

### opsx-controller (plan-level)

The native Claude Code workflow provides plan authoring:

- `opsx-plan` — author and validate a phased implementation plan with the
  authoring skill and `opsx-plan-author` agent. It is not an installed runtime
  CLI.

Per-change proposal, apply, and archive operations remain upstream OpenSpec
workflows; this adapter does not install controller-round execution agents.
After editing `.claude/agents/`, restart Claude Code so the updated workflow
is loaded.

### Plan Authoring

Use `/opsx-plan <planning request>` to author a phased implementation-plan
markdown document. The skill reads the shared reference, validates the
request, delegates to the `opsx-plan-author` agent, and reports whether
Claude Code-backed compile self-checking ran. Detailed plan conventions
(structure, dependency rules, compile semantics) live in the
plan-authoring reference, not in the skill or agent body.
