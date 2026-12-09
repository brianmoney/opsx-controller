# Proposal: add-plan-handoff-gate

## Why

The plan-level `opsx-orchestrator` delivered change 1 of the KF Admin Panel plan
with the implementation **source-accepted but uncommitted**, yet recorded:

- `archive_only: true`
- `implementation_paths: 0`
- “**No open blockers**”

The archive commit contained only the archive move and two canonical specs. The
41 implementation files existed only in the working tree. The next run would
have started change 2 on a non-reproducible baseline, and a fresh checkout
would have the specs but no admin code.

The orchestrator did not miss the information. It explicitly recorded
“SOURCE-ACCEPTED BUT UNCOMMITTED” and deferred the decision to the operator.
Its definition of done ended at “change archived,” not at “repository is ready
for the next change.” The archiver committed archive-only because the
orchestrator passed no implementation scope. The reviewer reviewed the change
diff, not the handoff, and its test matrix missed error-path, cache-key, and
maximum-size defects.

The goal is unattended plan execution across phases. That requires a mandatory,
machine-checked phase transition: a change is not done until its implementation,
plan, evidence, and next-phase prerequisites are reproducible from `HEAD`.

## What Changes

- Add a mandatory **Phase Transition Gate** to `opsx-orchestrator`, executed
  after archive and before the next change.
- Add **`opsx-integration-auditor`**, a fresh read-only agent whose only job is
  to prove or disprove `handoff_ready` from the committed repository state.
- Add **`opsx-repo-hygiene`**, a scoped writer used only to repair what the
  auditor finds: commit the accepted implementation and plan, ignore run-local
  state, and repair evidence/scripts. It must not invent source scope.
- Make `handoff_ready` part of the orchestrator’s definition of done, ledger,
  and final report. “No open blockers” is forbidden while handoff is not ready.
- Require the archiver to receive an implementation file set when the source
  differs from `HEAD`; an archive-only commit SHALL fail closed as an ambiguous
  archive scope, not report completion.
- Treat an operator-imposed archive-only restriction as a **handoff blocker**
  unless the operator explicitly waives continuation to the next change.
- Add an adversarial coverage checklist to the plan-level reviewer: expected
  read-error taxonomy, invalid-parameter cache collisions, maximum response/page
  sizes, permission-denied and malformed persisted state, and next-phase
  compatibility.
- Reserve cleanup dispatches in the run budget. Review cycles must not consume
  the entire budget before the handoff gate runs.

## Impact

- **Agents/surfaces:** `adapters/opencode/agents/opsx-orchestrator.md`, new
  `adapters/opencode/agents/opsx-integration-auditor.md`, new
  `adapters/opencode/agents/opsx-repo-hygiene.md`,
  `adapters/opencode/agents/opsx-review.md`, and the canonical
  `core/phase-agents/archiver.md` plus generated adapter outputs.
- **Specs:** new capability `plan-handoff-gate`; added requirements in
  `archive-commit-hygiene` and `reviewer-corrective-handoff`.
- **Tests:** orchestrator/agent contracts, archiver archive-only refusal,
  reviewer checklist presence, and generated-file parity.
- **Docs:** `AGENTS.md`, `README.md`, and `docs/adapters.md` describe the
  phase-transition gate and the two new agents.
- **Compatibility:** additive for existing `opsx-plan` direct dispatch. The new
  gate applies to the plan-level `opsx-orchestrator` path; existing single-change
  `/opsx-ship` behavior is unchanged.
