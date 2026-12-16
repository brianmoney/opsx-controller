---
description: Author one phased OpenSpec implementation-plan markdown document in Claude Code and report the read-only structural validator's result truthfully.
argument-hint: [planning-request]
disable-model-invocation: true
allowed-tools: Read, Glob, Grep, Bash, Agent(opsx-controller:opsx-plan-author)
---

Author exactly one phased implementation plan markdown document.

Resolved inputs:

- Planning request: `$0`
- Remaining request tokens: `$1 $2 $3 $4 $5 $6 $7 $8 $9`

Entry rules:

- If the planning request is empty, stop and report that
  `/opsx-controller:opsx-plan <what to plan, with source material references>`
  is required.
- Do not author more than one plan document in a single invocation.

Workflow:

1. Read `CLAUDE.md` if it exists.
2. Read `AGENTS.md` if it exists.
3. Read the installed plan-authoring reference:
   `.claude/opsx-controller/plan-authoring.md` (project-first) or
   `~/.claude/opsx-controller/plan-authoring.md` (global fallback). This
   reference contains the document structure, the validator-checked
   structural rules, dependency rules, current OpenSpec facts, and
   plan-quality heuristics. If neither the project-level nor the global
   `plan-authoring.md` exists, stop and report that the shared
   plan-authoring guidance is unavailable; do not author from memory, do
   not reproduce a convention, and do not claim the reference was read.
4. Delegate the authoring work to the `opsx-controller:opsx-plan-author`
   agent.
5. Pass the full request as:
   - `PLANNING_REQUEST: $0 $1 $2 $3 $4 $5 $6 $7 $8 $9`
6. Return the agent's final result to the operator.

Command namespaces:

- Upstream OpenSpec provides per-change commands (`/openspec-propose`,
  `/openspec-apply-change`, `/openspec-archive-change`).
- The `opsx-orchestrator` conducts plan-level work; `opsx-validate` (or
  `scripts/opsx-validate` from a repository checkout) validates plan
  structure; an installed global entry point is
  `~/.local/bin/opsx-validate`.

The authoring result must distinguish between:

- markdown authored and the read-only validator self-check passed
- markdown authored but not validated because no validator entry point
  resolved (`scripts/opsx-validate` from a repository checkout,
  `.opsx-controller/bin/opsx-validate` after a project install,
  `~/.local/bin/opsx-validate` after a global install, or `opsx-validate` on
  `PATH`)

Never present markdown authoring as a compile or TOML-manifest result. There is
no compilation step: no compile adapter, compile client, controller model, or
manifest is involved in authoring. The validator proves a split entry's mapped
obligation partition only; completeness of the obligation map remains the
orchestrator's and materializer's judgment.
