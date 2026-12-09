# add-autonomous-plan-continuation Tasks

## 1. Contracts and fixtures

- [x] 1.1 Update `tests/adapters/handoff_fixture.py` so the audit no longer
  requires `openspec/changes/<next>/proposal.md`; keep the planned-slug
  collision check and dependency-readiness check, and expose a helper that
  distinguishes a collision from an unauthored proposal.
- [x] 1.2 Replace the fixture's `branch-upstream` check with a
  `local-only-delivery` check that passes on a committed local branch with no
  remote upstream and reports an existing upstream as informational.
- [x] 1.3 Add fixture support for an evidence-retention blocker whose repair can
  supersede a manifest/checksum, plus a second case where the artifact is gone
  and must be recorded as `unqualified`.
- [x] 1.4 Add fixture helpers for resolving `human_gates` (explicit input, then
  plan frontmatter, then empty), rejecting unknown slugs, and reporting the
  stop before a gated change.
- [x] 1.5 Add a fixture helper for a `cap_override` ledger record and for
  deciding continue-versus-stop when a cap is reached.
- [x] 1.6 Update `tests/adapters/test_plan_handoff_gate.py` to expect
  `local-only-delivery` instead of `branch-upstream`, remove the
  `next-change-intake` proposal expectation, and replace the
  operator-decision example with a true human-only boundary.
- [x] 1.7 Update the existing repair-loop test in
  `tests/adapters/test_plan_handoff_gate.py` so a third repair round is allowed
  with a recorded justification and a cap alone does not force a stop.
- [x] 1.8 Narrow the slug-collision fixture to plan-reachable occupants: a
  plan-reachable occupant is an orchestrator-owned `resolve-slug-collision`
  repair, an out-of-plan occupant is an `operator-decision` stop, and no
  harness-only `git mv` clears an out-of-plan change.
- [x] 1.9 Read and validate the evidence manifest at `HEAD`, require non-empty
  string `path` and `sha256` for every indexed member, and distinguish
  absent-at-HEAD, worktree-only, unreadable/malformed, and
  committed-but-missing-from-worktree states.

## 2. Human-gate authoring surface

- [x] 2.1 In `core/plan-authoring.md`, add `human_gates` to the frontmatter
  example and document it as an optional list of exact plan change slugs.
- [x] 2.2 In `core/plan-authoring.md`, state the semantics: a listed change is
  operator-gated for a model-level run, is not started by
  `opsx-orchestrator`, and is distinct from the compiled-manifest
  `pause_before` gate.
- [x] 2.3 In `core/plan-authoring.md`, state that an absent or empty field means
  no gates and that an unknown slug is an authoring defect / fail-closed
  preflight error.
- [x] 2.4 In `adapters/opencode/commands/opsx-plan.md`, require the author to
  declare `human_gates` when the plan contains operator-gated changes, verify
  every slug against the plan's `### Change:` headings, and report the declared
  gates in the final response.
- [x] 2.5 In `adapters/opencode/commands/opsx-plan.md`, document that an
  explicit `HUMAN_GATES` runtime value overrides the frontmatter list and is not
  an authoring edit.

## 3. Orchestrator autonomy

- [x] 3.1 In `adapters/opencode/agents/opsx-orchestrator.md`, add a `HUMAN_GATES`
  field to the input contract with resolution order: explicit input, then plan
  frontmatter `human_gates`, then empty.
- [x] 3.2 Add an "Autonomy scope" section that distinguishes
  orchestrator-owned changes from human-gated changes and lists the internal
  decisions the orchestrator makes without asking.
- [x] 3.3 Add the rule that the orchestrator never asks for an internal
  repository, evidence, commit, or intake decision and records each autonomous
  decision with its basis in the ledger.
- [x] 3.4 Add the local delivery contract: local commits and amendments through
  the archiver/hygiene workers, no push, no remote branch, no pull request, no
  merge, and no amendment of commits the worker does not own.
- [x] 3.5 Replace the hard `MAX_DISPATCHES` and corrective/repair round stops
  with the advisory-cap rule and a `cap_override` ledger entry naming the cap,
  consumed count, remaining work, justification, and re-evaluation checkpoint.
- [x] 3.6 Add the rule that the orchestrator must not stop solely because a cap
  or the three-dispatch handoff reserve was reached.
- [x] 3.7 In Stage selection, stop before a resolved human-gated change, do not
  author/implement/review/archive it, and report the resume instruction; do not
  start a later change whose dependency is gated.
- [x] 3.8 Remove the next-change proposal/intake precondition from the
  handoff-ready criteria; keep only the planned-slug collision and dependency
  checks.
- [x] 3.9 Replace the upstream/no-push-waiver criterion with local-only
  delivery and report an existing upstream as informational.
- [x] 3.10 Add post-archive carry-forward to the ledger and final report:
  originating change, current change, locus, evidence, impact,
  `blocks-later-change`, and disposition.
- [x] 3.11 State that the orchestrator does not reopen an archived change, edit
  an archived delta, or insert an unplanned follow-up change mid-plan, and
  reports remaining follow-ups after the plan's changes finish.
- [x] 3.12 Update the worker invocation fields so the archiver is always passed
  the explicit `IMPLEMENTATION_PATHS` scope when source differs from the archive
  parent.

## 4. Integration auditor

- [x] 4.1 In `adapters/opencode/agents/opsx-integration-auditor.md`, remove
  `next-change-intake` as an intake-artifact requirement; keep a slug check that
  fails only when a different change occupies the planned slug (an active
  directory declaring the planned next change is that change already active) and
  a check that dependencies are archived or deferred.
- [x] 4.2 Replace the `branch-upstream` check with `local-only-delivery`:
  committed local `HEAD` passes, an existing upstream is informational, and no
  no-push waiver is requested.
- [x] 4.3 Keep every hard check unchanged: tracked tree clean, source manifest
  at `HEAD`, plan at `HEAD`, archive commit implementation paths, run state
  ignored, scripts from `HEAD`, and fresh-checkout qualification.
- [x] 4.4 Change evidence handling so a retention gap returns an explicit
  repair action when an artifact can be superseded, or an `unqualified`
  carry-forward when the artifact is gone; never an operator decision by
  default.
- [x] 4.5 Reserve `next_action: stop` and `repair.action: operator-decision` for
  a true human-only boundary; explicitly forbid stop for an unauthored next
  change, a missing upstream, run-state ignore work, a script path, or a cap;
  add a `repair-evidence` action and a carry-forward field to the blocker output
  contract.
- [x] 4.6 Update the auditor's verdict section so an `unqualified` evidence
  check with a recorded carry-forward can coexist with `handoff_ready: true`
  when the missing artifact is not the sole basis of an accepted claim.
- [x] 4.7 Update the auditor report so it never claims a missing artifact was
  verified and names the dead manifest reference and the unqualified claim.

## 5. Repository hygiene

- [x] 5.1 In `adapters/opencode/agents/opsx-repo-hygiene.md`, add the phased
  repair contract: Phase A safe baseline (accepted source, plan, `.gitignore`,
  perf/evidence script path repair) before Phase B evidence.
- [x] 5.2 State that a repairable evidence or process blocker must not prevent
  the Phase A baseline commit, that an operator authority restriction still
  bounds the commit and remains a stop, and that the report names each phase,
  its commit, and what remains.
- [x] 5.3 Add bounded evidence authority: add evidence, supersede a manifest
  entry or versioned file, update a checksum, preserve originals byte-for-byte,
  and never claim a missing artifact is verified.
- [x] 5.4 Keep the prohibition on product-behavior changes and code-review
  finding closure.
- [x] 5.5 Allow amending only a commit the writer created in the current round
  while it is still `HEAD`; forbid rebase, reset, force-push, and amending
  another worker's or an earlier change's commit.
- [x] 5.6 Extend the final JSON contract with the phase list, phase commits, the
  amended-commit SHA when applicable, evidence actions, and the remaining
  unqualified items.
- [x] 5.7 Keep the explicit-pathspec staging rule and the refusal to invent
  scope unchanged.

## 6. Archiver scope

- [x] 6.1 In `core/phase-agents/archiver.md`, clarify that the plan-level
  orchestrator must pass the explicit `IMPLEMENTATION_PATHS` scope when
  tracked/untracked source differs from the archive parent.
- [x] 6.2 In `core/phase-agents/archiver.md`, state that an archive-only commit
  is not handoff-ready and that the existing archive-only refusal remains in
  force.
- [x] 6.3 Do not weaken the existing scope, staged-set inspection, or
  archive-only rejection requirements.
- [x] 6.4 Regenerate every adapter and plugin archiver output with
  `python3 scripts/generate-phase-agents.py`.
- [x] 6.5 Run `python3 scripts/generate-phase-agents.py --check` and confirm no
  drift.

## 7. Reviewer, change writer, and implementer

- [x] 7.1 In `adapters/opencode/agents/opsx-review.md`, keep the adversarial
  coverage matrix and `coverage[]` contract unchanged.
- [x] 7.2 Add carry-forward classification: a finding against an already
  archived change is a carry-forward item with the archived origin, not a
  `fix` verdict or corrective handoff against that archive.
- [x] 7.3 State that a defect newly exposed or worsened by the active diff is
  reported against the active change, with the archived origin named.
- [x] 7.4 In `adapters/opencode/agents/opsx-change-writer.md`, state that it does
  not amend or fix a prior archived change while authoring a later change,
  including changes 2 and 3, and records the item as out-of-scope
  carry-forward.
- [x] 7.5 In the plan-orchestrator mode of
  `adapters/opencode/agents/opsx-implementer.md`, apply the same prohibition and
  require the carry-forward item in the output contract when one is encountered.
- [x] 7.6 Keep the controller-round mode of `opsx-implementer` unchanged.

## 8. Tests and contracts

- [x] 8.1 Add `tests/adapters/test_autonomous_plan_continuation.py` with
  contract assertions for the orchestrator's autonomy scope, `HUMAN_GATES`
  resolution, local-only delivery, advisory caps, carry-forward, and the human
  gate stop.
- [x] 8.2 Add contract assertions that the auditor no longer requires the next
  proposal or an upstream, still contains every hard check, and reserves `stop`
  for a human-only boundary.
- [x] 8.3 Add contract assertions for phased hygiene repair, evidence
  supersession, original preservation, and own-commit-only amendment.
- [x] 8.4 Add contract assertions that `opsx-review`,
  `opsx-change-writer`, and `opsx-implementer` carry forward prior archived
  findings instead of reopening them.
- [x] 8.5 Extend `tests/adapters/test_plan_orchestrator_contract.py` with
  `human_gates` assertions for `core/plan-authoring.md` and
  `adapters/opencode/commands/opsx-plan.md`.
- [x] 8.6 Add behavior assertions to `tests/adapters/test_plan_handoff_gate.py`
  for: an unauthored next change passes, a slug collision fails, a local branch
  without upstream passes, baseline commits before evidence, a missing artifact
  stays unqualified, and a gated change is not started.
- [x] 8.7 Add a behavior test that a cap override permits a third repair round
  and that a cap alone does not produce a stop.
- [x] 8.8 Run `python3 -m unittest discover -t . -s tests` and
  `node tests/opencode/test-opsx-usage-emitter.js`; both pass.
- [x] 8.9 Add manifest-validation tests for an empty path, missing key, `null`,
  malformed JSON, unreadable bytes, a manifest absent at `HEAD` but present in
  the worktree, and a committed manifest missing from the worktree.
- [x] 8.10 Assert that the change-writer `carry_forward` contract includes both
  `observed` and `required`.
- [x] 8.11 Add behavior tests that a plan-reachable slug collision is an
  orchestrator repair and an out-of-plan collision stops without repository
  mutation.

## 9. Documentation

- [x] 9.1 Update `AGENTS.md` "Plan-level agent set" and "Phase Transition Gate"
  to describe autonomous continuation, local-only delivery, advisory caps,
  `human_gates`, and carry-forward.
- [x] 9.2 Update `README.md` "Phase Transition Gate" with the same operating
  model and the statement that an archive-only commit is not handoff-ready.
- [x] 9.3 Update `docs/adapters.md` OpenCode section with the updated
  orchestrator/auditor/hygiene contracts, `human_gates`, and the no-push
  delivery model.
- [x] 9.4 Document in `AGENTS.md` and `README.md` that `human_gates` is a
  model-level plan field distinct from the compiled-manifest `pause_before` gate.

## 10. Installer and validation

- [x] 10.1 Run the OpenCode adapter installer into a temporary `HOME` under
  `/tmp/opencode` with `bash install.sh --global --only opencode --verify` and
  confirm the updated agents, the `/opsx-plan` command, and the plan-authoring
  reference are deployed.
- [x] 10.2 Confirm the temporary-`HOME` install reports verification success for
  the OpenCode adapter and does not modify this repository's worktree.
- [x] 10.3 Run `openspec validate add-autonomous-plan-continuation --strict` and
  confirm it passes with no warnings.
- [ ] 10.4 After merge, the maintainer re-runs `bash install.sh --global
  --verify` on the real machine to deploy the updated agents and reference
  (manual).
