---
name: opsx-plan
description: Author one phased OpenSpec implementation-plan markdown document in DSH and report the read-only structural validator's result truthfully.
disable-model-invocation: true
---

Author exactly one phased OpenSpec implementation plan markdown document for
this repository.

Resolved inputs:

- Planning request: the text of the user message after the `/opsx-plan` token.
- If the planning request is empty, stop and report that
  `/opsx-plan <what to plan, with source material references>` is required.
- Do not author more than one plan document in a single invocation.

Before writing, read:

1. `AGENTS.md` if it exists.
2. Any source material referenced in the request (review findings, design
   notes, attached files).
3. The installed plan-authoring reference:
   `.opsx-controller/dsh/plan-authoring.md` (project-first) or
   `~/.config/opsx-controller/dsh/plan-authoring.md` (global fallback). This
   reference contains the document structure, the validator-checked structural
   rules, dependency rules, current OpenSpec facts, and plan-quality heuristics.
   Follow it exactly. If neither path exists, stop and report that the shared
   plan-authoring guidance is unavailable; do not author from memory, do not
   reproduce a convention, and do not claim the reference was read.
4. The existing capability list under `openspec/specs/` so capability
   references are real and proposed capabilities are genuinely new.
5. Existing change ids under `openspec/changes/` and
   `openspec/changes/archive/` so new slugs do not collide.

Authoring rules:

- Resolve the output path: use a path named in the request; otherwise write to
  `docs/plans/<kebab-case-topic>-plan.md`. If the output file already exists,
  stop and report it unless the request explicitly says to replace or revise it.
- Declare the plan's blocking threshold in frontmatter as
  `acceptance: poc | phase | release`. Use `poc` only for a bounded proof of
  concept, `phase` when phase gates are the acceptance unit, and `release` when
  release qualification is in scope. The default is `poc`.
- Declare `human_gates` in the frontmatter when the plan contains an
  operator-gated change. The value is a list of exact change slugs, and every
  listed slug must also appear as a `### Change:` heading in the document.
  Omit the field, or declare an empty list, when no change is operator-gated. A
  change listed in `human_gates` stops the model-level `opsx-orchestrator` run;
  it is not a manifest field.
- Do not edit the plan to record a run-level gate decision. An explicit
  `HUMAN_GATES` value passed to a model-level run replaces the frontmatter list
  for that run and is a runtime input, not an authoring edit.
- Record an advisory sizing observation for each change before writing it: an
  approximate named-surface count, pages/endpoints/routes, acceptance scenarios,
  tasks, and expected production diff. These counts are observations, never
  gates. One cohesive feature is one node by default; split only when the work
  is genuinely orthogonal or must be delivered as independent deploy/rollback
  units. A large cohesive change does not split merely because it crosses a
  numeric threshold.
- Enumerate each change's error taxonomy, scope and registry cases, cache
  invariants, parity checks, and guards before writing the proposal, design,
  tasks, and spec deltas. The enumeration is the change's accepted surface.
- Declare `split_authorizations` only when the plan preauthorizes an exact named
  replacement for genuinely orthogonal work. Follow the plan-authoring
  reference for every required field, including each parent, child, dependency,
  obligation map, and aggregate exit. Omit the field when no exact replacement
  is authorized.
- A `### Change:` node may declare an optional `**Acceptance:**` override
  (`poc`, `phase`, or `release`) for that node only. It never lowers a
  mandatory gate.
- `split_authorizations` is model-level plan data read by `opsx-orchestrator`
  and checked by the read-only structural validator. It adds no compile or
  manifest step and must not be expressed as conditional prose or a conditional
  DAG.

Validator self-check:

- Resolve the read-only validator entry point project-first: use
  `scripts/opsx-validate <doc>` from the repository checkout when it exists,
  otherwise `.opsx-controller/bin/opsx-validate <doc>` after a project install,
  otherwise `~/.local/bin/opsx-validate <doc>` after a global install, and
  otherwise `opsx-validate <doc>` when it resolves on `PATH`.
- Run the validator over the authored document and read its diagnostics. A
  clean run prints nothing and exits zero. Fix the section, slug, dependency,
  phase, gate, acceptance, or split defect every diagnostic names, then re-run
  until it exits zero.
- If none of those entry points resolves, report in the final response that the
  markdown plan was authored but not validated, and name the entry point you
  could not find. Exit `2` means the check could not run at all; report that as
  an environment problem, not an authoring defect.
- The validator proves a split entry's mapped obligation partition only.
  Completeness of an obligation map, each child's need for each predecessor, and
  successor rewiring remain the orchestrator's and materializer's judgment, so a
  validator pass is necessary and not sufficient for split authority.

Self-verification before the final response:

1. Re-scan every `**Depends on:**` paragraph against the structural rules in
   the plan-authoring reference. Confirm no unintended backticked slug or
   `Phase N` reference appears.
2. Verify each change's advisory sizing observation is recorded and that its
   acceptance scenarios and tasks cover only its enumerated surface.
3. Confirm the frontmatter declares `acceptance`, and verify every
   `human_gates` entry matches a `### Change:` heading exactly.
4. Verify every `split_authorizations` entry against the plan-authoring
   reference and the document's `### Change:` headings.
5. Confirm the validator self-check result, or report why the entry point was
   unresolvable.

Final response requirements:

- Do not repeat the document body.
- Report the output path, declared `acceptance` tier, any per-node
  `**Acceptance:**` overrides, phase and change counts, proposed capabilities,
  declared `human_gates` (or that the plan declares none), declared
  `split_authorizations` (or that the plan declares none), the advisory sizing
  observation for each change, and the validator self-check result (or that it
  was unavailable).
- If the validator self-check could not run, explicitly say the markdown was
  authored but not validated, and name the entry point that did not resolve.
- State that no compile step and no plan dry run is required: the Markdown
  document is the direct input to the model-level orchestrator, and its
  structure was already checked by the read-only validator when one was
  available.
