# Phase Protocol

The native `opsx-orchestrator` conducts plan-level OpenSpec work by delegating
to phase agents. There is no per-change controller state contract.

Implementer inputs include `PLAN_PATH`, `ACCEPTANCE`, `BASE_REV`,
`EVIDENCE_DIR`, `REVIEW_FINDINGS`, and `CYCLE`. The archiver also receives
`ROUND` and `STATE_FILE` as fixed compatibility inputs; they do not imply a
per-change state store.

Implement phase:

- executes the next required change work
- keeps edits minimal and in scope
- updates the change task list as work completes
- when `LATEST_FIX_PROMPT` is non-empty, treats every finding, corrective
  guideline, and verification requirement in that handoff as the
  highest-priority retry scope
- if the handoff conflicts with live artifacts or repository evidence, returns
  a blocked result instead of inventing an alternative correction
- returns machine-readable status, task counts, touched files, broader known
  change files, and optional cache enrichment
- classifies a task line whose text ends with `(manual)` as an operator-only
  manual task, which may remain unchecked
- reports `status=implemented` for verified progress in the current round even
  when additional automatable work remains; the controller independently gates
  advancement on the active task list and consumes the normal round budget
- reports `blocked` for a hard blocker that stops further progress, not merely
  because remaining work does not fit in one round; never checks unfinished
  work as complete

Review phase:

- validates the active change against current tasks, specs, and repo guidance
- treats any critical, warning, or note finding as a failure
- for a failed review, returns a self-contained corrective `fix_prompt` with
  labeled `CHANGE`, `FINDINGS`, `CORRECTIVE GUIDANCE`, and `VERIFY` sections
  so the next implementer can act without rediscovering the reviewer's findings
- `CHANGE` identifies the active change; `FINDINGS` lists every blocking
  finding with severity, relevant file or symbol, observed behavior, and
  required behavior; `CORRECTIVE GUIDANCE` prescribes the implementation
  approach; `VERIFY` names the focused regressions and validation commands
- returns an empty `fix_prompt` only for a zero-finding passing verdict
- when `TASK_COUNTS.complete < total`, reads the tasks file and fails the
  review with a blocking finding per unchecked non-`(manual)` task; unchecked
  `(manual)` tasks never produce findings on their own

Archive phase:

- validates archive readiness non-interactively
- determines explicit archive scope before mutating files
- syncs delta specs when unambiguous
- archives the change and creates the archive commit only when the staged set is
  clean
- fails closed on unchecked `- [ ]` tasks except those marked `(manual)`;
  pending `(manual)` tasks are surfaced to the operator as a post-archive
  checklist
- returns either a success payload or blocked triage

Machine-readable outputs should be JSON when the host client supports it.

## Completion and deferral handoff

Apply the evidence and impact rules in both phases. Keep requirement,
execution-path, observation-source, and verification
references in existing change artifacts. Summarize what was implemented,
verified, and explicitly deferred in the existing result `summary`.

An accepted deferral is reflected in the agreed scope/specs and retained as an
identified plain follow-up outside the active task checkboxes. It does not
produce another implementation round or a review finding solely because it is
unimplemented. A worker's deferral label alone is not acceptance; active
unchecked automatable tasks and unsupported required guarantees still block.
No new JSON fields or phase statuses are needed.

## Convergence

Convergence follows fix-while-narrowing on stable blocker identity. Continue a
fresh review only when blocking findings shrink with closure evidence; new,
renamed, split, downgraded, or non-shrinking blockers stop progress. No numeric
round limit substitutes for this rule; an explicitly supplied wall-clock budget
is only a runaway guard.
