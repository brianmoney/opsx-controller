---
description: Author one phased OpenSpec implementation-plan markdown document in Claude Code and report the read-only structural validator's result truthfully.
argument-hint: [planning-request]
disable-model-invocation: true
---

Author exactly one phased implementation plan markdown document.

Resolved inputs:

- Planning request: `$0`
- Remaining request tokens: `$1 $2 $3 $4 $5 $6 $7 $8 $9`

Input rules:

- If the planning request is empty, stop and report that
  `/opsx-plan <what to plan, with source material references>` is required.
- Do not author more than one plan document in a single invocation.

Workflow:

1. Read `CLAUDE.md` if it exists.
2. Read `AGENTS.md` if it exists.
3. Delegate the authoring work to the `opsx-plan-author` agent.
4. Pass the full request as:
   - `PLANNING_REQUEST: $0 $1 $2 $3 $4 $5 $6 $7 $8 $9`
5. Return the agent's final result to the operator.

The authoring result must distinguish between:

- markdown authored and the read-only validator self-check passed
- markdown authored but not validated because no validator entry point
  resolved (`scripts/opsx-validate` from a repository checkout,
  `.opsx-controller/bin/opsx-validate` after a project install,
  `~/.local/bin/opsx-validate` after a global install, or `opsx-validate` on
  `PATH`)

Never present markdown authoring as a compile or TOML-manifest result. There is
no compilation step: no compiler, compile client, controller model, or
manifest is involved in authoring. A validator pass is necessary and not
sufficient for split authority — completeness of an obligation map stays the
orchestrator's and materializer's judgment.
