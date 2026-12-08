# Proposal: fix-opsx-ship-review-shell-and-handoff

## Why

One `/opsx-ship` run was reconstructed from its persisted session store
(`/home/brian/knowledge-forge`, change `add-dsh-portal-log-tail`, 17:18–20:19,
18 sub-dispatches, ~$0.41). Two defects are reproducible from that record, and
both live in the conductor contract itself.

**Defect A — the conductor's reviewer dispatch contradicts the reviewer's own
configured shell deny.** The canonical body never tells a child to activate a
virtualenv. The conductor invented that preamble on its own, repeatedly, in its
dispatch prompts, verbatim: `` `source .venv/bin/activate` first ``. The
read-only reviewer surface denies it explicitly at
`adapters/opencode/agents/opsx-review.md:65` (`bash: { "*": allow, ...,
"source *": deny }`). Across every reviewer session in the store, 9 shell
commands contained `source .venv` and 9/9 returned
`permission.rejected: Permission denied: shell`; sessions that issued only
git-level commands completed (36/36, 24/24, and 58/58 commands approved). Cost
in the audited run: three wasted reviewer dispatches — 0.8 min aborted, 14.7 min
reviewed with zero gates provable, 1.0 min hard-blocked — about 16.5 minutes
lost.

The second-order effect is worse than the lost time. Because the reviewer could
not run the gates, the conductor abandoned the read-only reviewer and cleared
the archive gate with two `general` dispatches titled "Fresh gate-backed review
round 2" and "Fresh pre-archive review round 3". `general` is not `edit: deny`,
so the read-only invariant was silently dropped at exactly the gate that
matters, while the ledger still recorded a fresh review.

(`source` in a one-shot shell is also a no-op: it cannot persist into the next
command. The correct instruction is the venv interpreter's absolute path, for
example `/repo/.venv/bin/python -m pytest`.)

**Defect B — the run can conclude without ever reaching handoff-ready.** The
canonical body's ordered lifecycle is resolve → author → validate → apply →
verify → review → archive. There is no commit stage, and the archive dispatch
prompt the conductor wrote said "Do not commit, stage, or push." The archive
delegate therefore returned `status: blocked` with:

> archive commit intentionally withheld per explicit dispatcher instruction…
> final HEAD does not contain them

listing 8 pending implementation paths plus the canonical spec sync and the
moved archive directory. The conductor read that as expected — recording that it
"reports blocked only because no commit was made — which is expected, since I
instructed no commit" — and continued to a success report.

This repository's own rule (`AGENTS.md`, and
`openspec/specs/plan-handoff-gate/spec.md`) is explicit: an archive whose
accepted source is outside `HEAD` "is not handoff-ready and is not completion",
and an operator waiver there "is a **stop**, not a handoff". So a `/opsx-ship`
run can currently report success while leaving the entire change as an
uncommitted working-tree delta. Delivery in this repository is local-only:
commit, no push, no pull request, no merge.

## What Changes

- **Add a delegated-shell instruction rule to the canonical conductor body.**
  Every dispatch that asks a child for shell work must name a command form that
  child's own configured permission allows: the venv interpreter by absolute
  path, never a `source` activation preamble, never an interpreter or shell
  wrapper used to slip past a deny, and never a proposal to loosen any agent's
  permission rules.
- **Treat a child's permission denial as a conductor dispatch defect**, not as a
  failed gate: record the denied command and the child, re-dispatch the same
  work once in a permitted form, and never substitute a wider-permission agent
  to obtain the same evidence.
- **Constrain who may clear the review gate.** Only a fresh dispatch of the
  read-only reviewer worker may clear it; a delegate without that read-only
  configuration may supply supporting context but cannot clear the gate.
- **Add commit and handoff stages to the ordered lifecycle.** The archive
  dispatch carries commit authority (local only) so the accepted implementation
  paths, the spec sync, and the archive move reach `HEAD` together.
- **Add a named fail-closed handoff gate.** The run shall not report a
  conclusion while accepted implementation paths are absent from `HEAD`, and an
  archive delegate's `blocked` record — including one caused by withheld commit
  authority — stops the run and is carried into the final report with its
  reason, pending paths, and triage.
- **Extend the final delegation ledger** with the commit identity, the handoff
  record (final `HEAD`, implementation paths, per-path proof outcome, plan
  proof outcome, worktree status), the unqualified gates, and every delegated
  permission denial.
- **Regenerate every committed surface** from the canonical body, including the
  hand-mirrored conductor agent body and the plugin bundle copy.

`opsx-plan`, `opsx-run`, plan manifests, the reviewer's permission
allowlist/denylist, and the state schema are deliberately unchanged.

## Impact

- **Affected spec:** `openspec/specs/per-change-conclusion-command` (two
  requirements modified — the lifecycle and the gates — and one added for the
  delegated-shell rule).
- **Affected surfaces:** `core/commands/opsx-ship.md` (single canonical source),
  the four generated command/skill surfaces, the hand-mirrored
  `adapters/opencode/agents/opsx-ship.md` body, and the plugin bundle copy
  regenerated from the adapter skill.
- **Affected tests:** `tests/adapters/test_ship_command_surfaces.py` gains
  assertions for the new contract text; the client-neutrality token list and the
  capability-restriction assertions must keep passing unchanged.
- **No state, telemetry, manifest, permission, or orchestrator behavior
  change.** No push, pull request, merge, or remote branch is introduced; the
  commit the new stage authorizes is local.
- **Out of scope of this change** (recorded, not fixed): the audited run's
  serial dispatch with zero concurrency, its 26 full test-suite runs, the three
  corrective rounds spent on advisory findings, and the truncated revision
  identity in its record.
