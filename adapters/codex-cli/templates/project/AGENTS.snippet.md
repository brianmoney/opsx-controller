## OpenSpec Controller Workflow

The shared plan-authoring reference is the single source of truth for
compilable plan documents. Read it first when you need the full machine-read
convention: `.codex/opsx-controller/plan-authoring.md` (project-first)
or `~/.codex/opsx-controller/plan-authoring.md` (global fallback).

### Upstream OpenSpec (per-change)

Upstream OpenSpec provides per-change commands:

- `$openspec-propose` — propose requirements and spec deltas for one change
- `$openspec-apply-change` — implement a single accepted change
- `$openspec-archive-change` — archive a completed change

These operate on individual OpenSpec change artifacts.

### opsx-controller (plan-level)

The controller provides plan-level orchestration:

- `$opsx-plan` — author a phased implementation plan with the authoring skill;
  it is not an installed runtime CLI.
- Plan-run is **unsupported** on Codex CLI. To work through a single change
  manually, use upstream `$openspec-apply-change` followed by review and
  `$openspec-archive-change`.

The adapter installs no execution agent. Per-change work uses the upstream
OpenSpec skills; plan execution uses a supported native orchestration client.

### Plan Authoring

Use `$opsx-plan <planning request>` to author a phased implementation-plan
markdown document. The skill reads the shared reference, validates the
request, and reports whether a compile adapter was available for
self-checking. Because Codex plan-run is unsupported, plan execution is
 performed by a supported native orchestration workflow or by applying
 individual changes manually. Detailed plan conventions
(structure, dependency rules, compile semantics) live in the
plan-authoring reference, not in the skill body.
