## OpenSpec Controller Workflow

The shared plan-authoring reference is the single source of truth for
compilable plan documents. Read it first when you need the full machine-read
convention: `.opencode/opsx-controller/plan-authoring.md` (project-first)
or `~/.config/opencode/opsx-controller/plan-authoring.md` (global fallback).

### Upstream OpenSpec (per-change)

Upstream OpenSpec provides per-change commands:

- `/openspec-propose` — propose requirements and spec deltas for one change
- `/openspec-apply-change` — implement a single accepted change
- `/openspec-archive-change` — archive a completed change

These operate on individual OpenSpec change artifacts.

### opsx-controller (plan-level)

The native OpenCode workflow provides plan authoring and model-level
orchestration:

- `opsx-plan` — author and validate a phased implementation plan using the
  installed authoring command/skill; it is not a deterministic runtime CLI.

The installed native agents include `opsx-implementer`, `opsx-review`, and
`opsx-archiver`; plan-level execution is driven by the native orchestrator.
After editing `opencode.json` or files under `.opencode/`, restart OpenCode so
the updated workflow is loaded.

### Plan Authoring

Use `/opsx-plan <planning request>` to author a phased implementation-plan
markdown document. The command reads the shared reference, validates the
request, delegates to the authoring agent, and reports whether compilation
self-checked. Detailed plan conventions (structure, dependency rules,
compile semantics) live in the plan-authoring reference, not in the command
body.
