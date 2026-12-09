# Design: add-autonomous-plan-continuation

## Context

`opsx-orchestrator` is the model-level, plan-level conductor. It holds no edit
or shell capability and delegates every write to a worker; it owns sequencing,
dispatch instructions, evidence adjudication, gate decisions, and the run
ledger. `add-plan-handoff-gate` added the mandatory Phase Transition Gate and
the two workers that make it real: the read-only `opsx-integration-auditor` and
the scoped `opsx-repo-hygiene` writer.

The gate fixed a real failure (a source-accepted but uncommitted change reported
as complete), but it encoded assumptions from a push-based, interactive run:

- it required the next change's proposal before handoff, even though that
  proposal is authored only after handoff;
- it required an upstream branch, even though this plan's delivery is local;
- it routed repairable evidence and policy gaps toward an operator decision;
- it treated dispatch and repair caps as terminal;
- it assumed one hygiene commit could clear every blocker, so an evidence
  blocker could prevent the accepted source baseline from being committed.

None of these are reproducibility requirements. They are internal process
choices, and the operator's instruction is that the orchestrator make them
itself for the plan's orchestrator-owned changes.

## Goals / Non-Goals

**Goals:**

- Let `opsx-orchestrator` drive changes 1–3 end-to-end without asking for
  internal repository, evidence, commit, or intake decisions.
- Keep the hard handoff guarantee: the accepted implementation, plan, evidence
  scripts, and run state are reproducible from `HEAD`.
- Make local commit and amend authority explicit and bounded.
- Give the plan a first-class `human_gates` declaration so the run stops at
  `add-container-admin-role` and nowhere else for policy reasons.
- Make caps advisory with a durable justification trail.
- Carry post-archive findings forward without reopening archived changes or
  inserting unplanned work.
- Let hygiene repair evidence without blocking the source baseline and without
  falsifying history.

**Non-Goals:**

- Changing the deterministic `opsx-plan` / `opsx-run` state machine or the
  compiled TOML manifest schema.
- Pushing, opening pull requests, creating remote branches, or merging.
- Reopening an archived change, editing an archived delta, or adding an
  unplanned change to the plan.
- Letting a worker change product behavior to make an audit check pass.
- Removing the adversarial review coverage matrix.
- Automatically fixing code defects that a review already dispositioned.

## Decisions

### D1. Distinguish orchestrator-owned changes from human-gated changes

A change is **orchestrator-owned** when it is in the plan and is not listed in
the resolved human-gate set. For those changes the orchestrator has standing
authority to make internal process decisions: author, implement, review,
repair, commit locally, amend its own commits, and continue. It does not ask the
operator to choose a pathspec, an evidence disposition, a commit boundary, or
whether to author the next proposal.

A **human-gated** change is a run boundary. The orchestrator may plan around it,
but it SHALL NOT author, implement, review, archive, or dispatch any work for
it. It stops before it, records the gate, and reports the exact resume
instruction. Later changes that depend on the gated change are not runnable
until the operator acts.

Rationale: "autonomous" is scoped authority, not a blanket permission to cross
an explicit operator gate.

### D2. Resolve human gates from explicit input, then frontmatter

Resolution order:

1. an explicit `HUMAN_GATES` invocation input, when present;
2. the plan frontmatter's `human_gates` list;
3. the empty list.

An explicit value replaces the frontmatter list rather than adding to it. An
explicit `HUMAN_GATES: none` is an operator decision to clear the plan's gates
for this run and is recorded verbatim. Entries are exact change slugs; a value
that names a change not in the plan is a preflight error, not a silently
ignored entry.

`human_gates` is deliberately *not* `pause_before`:

- `pause_before` is a compiled-manifest approval gate consumed by the
  deterministic `opsx-plan` runner.
- `human_gates` is plan frontmatter read by the model-level orchestrator. It is
  a run-level stop list and does not need a compiler change.

A plan may use both, but neither substitutes for the other. `## Suggested
Manual Gates` continues to describe `pause_before` placement for the
deterministic runner.

### D3. The next change's proposal is authored after handoff

The handoff question is "can the next change start reproducibly from `HEAD`?",
not "has the next change already been authored?". The next proposal is a
product of the next change's authoring stage, which runs after the gate.

The audit therefore:

- SHALL NOT require the next change's `proposal.md`, tasks, design, or spec
  deltas at `HEAD`;
- SHALL still check the next change's planned slug, and fail only when a
  *different* change occupies it: a directory declaring the planned next change
  is that change already active and passes, an archived-only directory carrying
  the same slug is informational context, and only another change's directory is
  a collision;
- SHALL classify a collision by whether the occupant is reachable from the plan.
  When the occupying change is one of the plan's changes or a declared
  dependency, the collision is a mutation-free `resolve-slug-collision` repair
  owned by the orchestrator: the occupant reaches its own archive through the
  plan's normal pipeline, which frees the slug, and no worker mutates it. When
  the occupying change is out-of-plan, the collision is a human-only stop:
  `handoff_ready: false`, `next_action: stop`, and an `operator-decision` blocker
  to resolve or rename the external change. The orchestrator and its workers
  SHALL NOT archive, rename, move, or rewrite an out-of-plan change;
- SHALL still check that the next change's plan dependencies are archived or
  accepted as deferrals, because an unmet dependency blocks starting it.

### D4. Local-only delivery, not a pushed branch

The run commits locally. The archive commit and handoff repairs are the
delivery evidence; a remote upstream is neither required nor a completion
criterion.

`branch-upstream` is removed from the handoff checks. It is replaced by a
reported `local-only-delivery` check: `HEAD` contains the work, no push or PR is
required, and a configured upstream, if one happens to exist, is informational.
The orchestrator SHALL NOT push, create a remote branch, open a pull request, or
ask for a no-push waiver.

Amend authority is bounded: a worker may amend a commit it created in the
current repair round, while that commit is still `HEAD`. If the commit already
has descendants, the worker creates a new commit instead of rebasing or
rewriting history. It never amends a commit created by the operator, the
archiver of an earlier change, or another worker.

### D5. Caps are advisory with a recorded justification

`MAX_DISPATCHES`, the review corrective-round limit, and the repair/audit round
limit are planning thresholds. When one is reached, the orchestrator SHALL
record a `cap_override` ledger entry naming:

- the cap and its value/source;
- the count already consumed;
- the concrete remaining work that justifies continuing;
- why continuing is safer than stopping;
- the next checkpoint at which the decision is re-evaluated.

It may then continue. It SHALL NOT stop solely because a numeric cap was
reached. It still stops for a real blocker: an unmet dependency, a human gate, a
plan/artifact contradiction, a safety or credential exposure, an audit blocker
with no scoped repair, or a human-only decision.

The three-dispatch handoff reserve remains a planning allowance. If the
remaining allowance is below it, the orchestrator records the shortfall and
continues under the advisory-cap rule instead of stopping for arithmetic.

### D6. Evidence gaps are repair or carry-forward, never an operator default

An evidence retention gap has three possible dispositions:

1. **repair** — a scoped writer can add evidence, supersede a manifest, or
   update a checksum from artifacts that still exist;
2. **unqualified carry-forward** — the original artifact is genuinely gone; the
   run records exactly what is missing, which committed manifest references it,
   and that it is unverified;
3. **stop** — only when the missing evidence is the sole basis for a claim the
   operator must adjudicate (for example a release qualification claim that
   cannot be supported at all).

`opsx-integration-auditor` SHALL return an explicit repair action for (1) and a
carry-forward record for (2). It SHALL reserve `next_action: stop` and
`action: operator-decision` for a true human-only boundary, not for ordinary
evidence or commit hygiene.

The auditor never claims an artifact is verified because a manifest says so. A
missing artifact is reported as missing.

The manifest itself is committed content and is read from `HEAD`, never from the
worktree. A committed manifest whose worktree copy is missing is still read from
`HEAD` and is not a missing artifact. A manifest that exists only in the worktree
is not committed content: it is blocked with a scoped repair to commit it, never
passed from the worktree copy.

Every indexed member SHALL declare a non-empty string `path` and a non-empty
string `sha256`: each `accepted[]` entry, the `plan` object, and each `evidence[]`
entry. A missing key, an empty string, `null`, or a non-string value is a
malformed manifest, not an entry to skip. A malformed, unreadable, or
worktree-only manifest is `unqualified` or blocked, never a pass, so an empty
path cannot satisfy `evidence-at-head`.

### D7. Hygiene repairs in phases

A single evidence or policy blocker must not hold the accepted source baseline
hostage. `opsx-repo-hygiene` repairs in phases:

- **Phase A — safe baseline.** Commit the accepted implementation pathspecs,
  the plan, the `.gitignore` entry for run state, and the perf/evidence script
  path repair. This is the commit that makes the change reproducible.
- **Phase B — evidence.** Add or supersede evidence, update manifests and
  checksums, and record what remains unqualified.

Phase A is committed even when Phase B is blocked by a policy question. The
phased report names each commit, what it carried, and what remains.

Evidence authority is bounded:

- the writer may add a new evidence file, append a superseding manifest entry,
  and update a checksum for an artifact it can actually read;
- it SHALL preserve historical originals byte-for-byte; superseding means a new
  version or an append-only pointer, never overwriting the retained original;
- it SHALL NOT claim a missing artifact was verified, and SHALL NOT fabricate a
  hash, command output, or timestamp;
- it SHALL NOT change product behavior or close a code-review finding.

### D8. Post-archive findings are carried forward

Archive remains a freeze. A defect discovered after a change is archived is
recorded as a carry-forward item with:

- the originating archived change and the current change;
- locus (`path[:symbol]`), observed behavior, required behavior, and evidence;
- impact and whether it affects a later planned change;
- disposition: `follow-up`, `carry-forward`, or `blocks-later-change`.

It does not reopen the archived change, edit an archived delta, or cause an
unplanned change to be inserted into the plan. If the defect makes a later
change's dependency or acceptance parameter impossible, that later change
blocks on its own terms; the archived change stays closed. Remaining
carry-forward items are reported after the plan's orchestrator-owned changes
finish.

`opsx-review` keeps its adversarial coverage matrix and classifies findings
against an archived change as carry-forward. `opsx-change-writer` and
`opsx-implementer` do not repair those findings while authoring or implementing
change 2 or 3. Both workers carry the same `carry_forward` fields in their output
contracts, including the archived origin, current change, locus, observed
behavior, required behavior, evidence, impact, `blocks_later_change`, and
disposition; a contract that omits `observed` or `required` is incomplete.

### D9. Archiver scope is clarified, not relaxed

The archiver already requires an explicit implementation scope when source
differs from the archive parent, and already refuses an archive-only scope in
that case. This change makes the division of responsibility explicit:

- the plan-level orchestrator must pass `IMPLEMENTATION_PATHS`;
- archive-only is `handoff_ready: false`, never completion;
- the archiver's existing refusal and staged-set inspection are unchanged.

### D10. Compatibility and rollout

The deterministic controller paths are untouched: `opsx-plan` compiles and runs
the same manifest, `opsx-run` runs the same single-change loop, and no TOML key
is added. The audit check list changes only for the model-level orchestrator
path.

The shipped agent files are OpenCode-only today. The canonical archiver body is
generated into every adapter, so the clarification is regenerated with
`python3 scripts/generate-phase-agents.py` and verified with `--check`.
Installer verification uses a temporary `HOME` so an unattended run never
mutates the maintainer's live configuration; the post-merge global reinstall
remains a manual maintainer step.

### Alternatives considered

- **Keep the next-proposal precondition and have the orchestrator author the
  next proposal before the audit.** Rejected: it inverts the stage order and
  makes the audit depend on work that has not been authorized yet.
- **Keep `branch-upstream` and record a blanket no-push waiver.** Rejected: a
  waiver turns a normal local-only run into a permanent exception and invites a
  stop when the waiver is missing.
- **Let the hygiene writer make one commit containing baseline and evidence.**
  Rejected: one unresolved evidence policy question then blocks the 41 source
  commits that actually make the change reproducible.
- **Encode `human_gates` in the compiled manifest.** Rejected for this change:
  the model-level orchestrator reads the markdown plan directly, and the
  deterministic runner already has `pause_before` with different semantics.
  Adding a second manifest gate would create two sources of truth.
- **Treat every cap as hard.** Rejected: a run that has safe, known work left
  should finish it and record why, not stop on arithmetic.

## Risks / Trade-offs

- **Autonomy can hide a bad decision.** Mitigation: every autonomous internal
  decision is a ledger event with its basis, and the final report names the
  decisions and carry-forward items.
- **Advisory caps can extend a runaway run.** Mitigation: a cap override
  requires concrete remaining work and a re-evaluation checkpoint; a real
  blocker still stops the run.
- **Carry-forward can defer a serious defect.** Mitigation: a carry-forward that
  affects a later change is marked `blocks-later-change`; the later change fails
  on its own acceptance rather than silently building on a broken contract.
- **Evidence supersession can look like history rewriting.** Mitigation:
  originals are preserved byte-for-byte and supersession is explicit and
  reported.
- **`human_gates` is another field to keep in sync.** Mitigation: unknown slugs
  are a preflight error, and the authoring reference and `/opsx-plan` command
  require the field to name real plan changes.

## Migration

No data migration. Existing plans without `human_gates` resolve to the empty
list and keep their current behavior. Plans that relied on a pushed branch for
handoff now pass without one, which is the intended local-only model. The KF
Admin Panel plan is expected to declare:

```yaml
human_gates:
  - add-container-admin-role
```

so the orchestrator drives changes 1–3 and stops before change 4. That plan
document is not part of this repository, so updating its frontmatter is an
operator/plan-owner action rather than a task in this change.

## Open Questions

None. The remaining choice — whether the operator later clears a human gate with
an explicit `HUMAN_GATES` override — is an operator action, not an unresolved
design input.
