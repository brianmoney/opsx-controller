# Proposal: add-autonomous-plan-continuation

## Why

`add-plan-handoff-gate` made archiving insufficient: a change is complete only
when a fresh auditor proves the repository is reproducible from `HEAD`. That
gate is correct, but its current contract still treats internal repository,
evidence, commit, and intake policy as operator business. In the KF Admin Panel
plan that produces the wrong behavior: the operator wants changes 1–3 driven to
completion without per-change questions, stopping only before
`add-container-admin-role`, which is the plan's one human gate.

Four concrete defects block that operating model:

1. **The audit requires the next change before handoff.** The
   `next-change-intake` check requires the next change's `proposal.md` at
   `HEAD`. But `opsx-change-writer` authors that proposal *after* the handoff
   gate releases the next change, so a correctly sequenced run can never be
   `handoff_ready` for an unauthored change.
2. **The audit requires a pushed branch.** `branch-upstream` demands a remote
   upstream or a no-push waiver, while this plan runs with local commits only:
   no push, no PR, no remote branch.
3. **Internal policy is escalated as a human decision.** A dead evidence path
   or a missing checksum can be repaired by a scoped writer, or carried forward
   as `unqualified`; today it can produce `next_action: stop`. Worse, a single
   policy blocker can prevent `opsx-repo-hygiene` from committing the accepted
   source baseline at all, leaving 41 implementation files uncommitted.
4. **Caps are terminal.** `MAX_DISPATCHES` and the two-round repair/review
   limits are treated as hard stops even when the remaining work is known and
   safe, so a run ends for arithmetic rather than for a real blocker.

The plan also has no first-class way to declare its one operator-gated change.
Prose in `## Suggested Manual Gates` describes a manifest `pause_before`, not a
run-level stop list, and the model-level orchestrator does not read the compiled
manifest.

## What Changes

- Define **autonomous continuation** for the plan's orchestrator-owned changes.
  `opsx-orchestrator` drives them end-to-end without asking for internal
  repository, evidence, commit, or intake decisions, and records the decisions
  it makes.
- Give the orchestrator **local commit authority**, exercised through its
  archiver and hygiene workers: local commits and amendments of its own commits
  only. No push, pull request, remote branch, or history rewrite.
- Make `MAX_DISPATCHES`, review-round limits, and repair/audit rounds
  **advisory**. The orchestrator may exceed a cap with a recorded
  justification and SHALL NOT stop solely because a cap was reached.
- Add **post-archive carry-forward** semantics. A defect found after archive is
  recorded with its locus, evidence, impact, and disposition; it does not reopen
  the archived change, edit an archived delta, or insert an unplanned change
  mid-plan. Remaining follow-ups are reported after the plan's changes finish.
- Add a `human_gates` plan-frontmatter field and an explicit `HUMAN_GATES`
  input. Resolution is explicit input first, then plan frontmatter, then empty.
  A listed change is operator-gated and is never started by the orchestrator.
- Change the auditor contract: remove the next-proposal precondition, keep only
  the planned-slug collision check; replace the pushed-branch check with a
  local-only delivery statement; make evidence gaps repairable or
  `unqualified` carry-forwards; reserve `stop` for a true human-only boundary.
  Keep every hard reproducibility check: source manifest at `HEAD`, plan at
  `HEAD`, archive commit implementation paths, clean tracked tree, ignored run
  state, scripts from `HEAD`, and fresh-checkout qualification.
- Make `opsx-repo-hygiene` repair in phases: commit the safe baseline (accepted
  source, plan, `.gitignore`, perf-script path repair) first, then repair
  evidence. It may add or supersede evidence and update manifests/checksums,
  preserving historical originals and never claiming a missing artifact is
  verified. It may amend only its own commits and stays local.
- Clarify `opsx-archiver`: the plan-level orchestrator must pass the explicit
  `IMPLEMENTATION_PATHS` scope, and an archive-only commit is not handoff-ready.
  The existing archive-only refusal and scope requirements stay in force.
- Keep the reviewer's adversarial coverage matrix, and make explicit that a
  post-archive finding is a carry-forward item. `opsx-change-writer` and
  `opsx-implementer` do not fix prior archived-change findings during changes 2
  and 3.

## Impact

- **Agents/surfaces:** `adapters/opencode/agents/opsx-orchestrator.md`,
  `opsx-integration-auditor.md`, `opsx-repo-hygiene.md`, `opsx-review.md`,
  `opsx-change-writer.md`, `opsx-implementer.md`, plus the canonical
  `core/phase-agents/archiver.md` and generated adapter outputs.
- **Plan authoring:** `core/plan-authoring.md` and
  `adapters/opencode/commands/opsx-plan.md` document `human_gates`.
- **Specs:** modified and added requirements in `plan-handoff-gate`; added
  requirements in `reviewer-corrective-handoff` and `plan-authoring-guidance`.
- **Tests:** new autonomy/human-gate/evidence-repair contracts, updated handoff
  fixture and existing handoff-gate contract assertions, generated-phase-agent
  parity, and installer verification.
- **Docs:** `AGENTS.md`, `README.md`, and `docs/adapters.md` describe autonomous
  continuation, local-only delivery, `human_gates`, and carry-forward.
- **Compatibility:** the deterministic `opsx-plan` / `opsx-run` paths and the
  compiled TOML manifest are unchanged. `human_gates` is read by the model-level
  orchestrator from plan frontmatter; it does not become a manifest key and does
  not replace `pause_before`. Autonomy is scoped: a run still stops at a
  declared human gate or a real blocker.
