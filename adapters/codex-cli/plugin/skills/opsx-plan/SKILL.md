---
description: Author one phased OpenSpec implementation-plan markdown document and report the read-only structural validator's result truthfully.
argument-hint: [planning-request]
disable-model-invocation: true
---

Author exactly one phased implementation plan markdown document.

Resolved inputs:

- Planning request: `$0`
- Remaining request tokens: `$1 $2 $3 $4 $5 $6 $7 $8 $9`

Entry rules:

- If the planning request is empty, stop and report that
  `$opsx-plan <what to plan, with source material references>` is required.
- Do not author more than one plan document in a single invocation.

Before writing, read:

1. `AGENTS.md` if it exists.
2. Any source material referenced in the request (review findings, design
   notes, attached files).
3. The installed plan-authoring reference:
   `.codex/opsx-controller/plan-authoring.md` (project-first) or
   `~/.codex/opsx-controller/plan-authoring.md` (global fallback). This
   reference contains the document structure, the validator-checked
   structural rules, dependency rules, current OpenSpec facts, and
   plan-quality heuristics. Follow it exactly.
4. If neither the project-level nor the global `plan-authoring.md` exists,
   stop and report that the shared plan-authoring guidance is unavailable;
   do not author from memory, do not reproduce a convention, and do not
   claim the reference was read.
5. The existing capability list under `openspec/specs/`.
6. Existing change ids under `openspec/changes/` and
   `openspec/changes/archive/`.

Resolve the output path: use a path named in the request; otherwise write to
`docs/plans/<kebab-case-topic>-plan.md`. If the output file already exists,
stop and report it unless the request explicitly says to replace or revise it.

Validator self-check:

Codex plan-run is unsupported — the Codex adapter defines no plan-execution
stage invokes. The authored plan is consumed by the model-level
`opsx-orchestrator` under a client that runs it, or individual changes are
applied through upstream `$openspec-apply-change`. Authoring itself needs no
compile
adapter and no manifest.

- Resolve the read-only validator entry point, project-first: use
  `scripts/opsx-validate` from the repository checkout when it exists,
  otherwise `.opsx-controller/bin/opsx-validate` after a project install,
  otherwise `~/.local/bin/opsx-validate` after a global install, and
  otherwise `opsx-validate` when it resolves on `PATH`.
- Run the validator over the authored document and read its diagnostics. A
  valid document prints nothing and exits zero; a diagnostic names the
  offending section, slug, edge, gate, or split field. Fix each defect the
  diagnostics name and re-run until it exits zero.
- When none of those validator entry points resolves, report honestly: state
  that the Markdown plan was authored but not validated, and name the missing
  entry point. Exit `2` means the check could not run at all — report that as an
  environment problem, not an authoring defect.
- The validator proves a split entry's mapped obligation partition only.
  Completeness of an obligation map, each child's need for each predecessor,
  and successor rewiring remain the orchestrator's and materializer's
  judgment, so a validator pass is necessary and not sufficient for split
  authority.

Self-verification:

Re-scan every `**Depends on:**` paragraph against the structural rules in the
plan-authoring reference. Confirm no unintended backticked slug or `Phase N`
reference appears.

Final response requirements:

- Do not repeat the document body.
- Report: the output path, phase and change counts, proposed capabilities,
  the validator self-check result (or that no validator entry point resolved),
  and the suggested manual gates.
- If no validator entry point resolved, explicitly say the markdown was
  authored but not validated, name the entry point, and state that Codex
  plan-run is unsupported.
- State that no compile adapter and no Codex plan-run adapter is needed for
  authoring: the Markdown document is the direct input to the model-level
  orchestrator.
