# Design: preserve-native-orchestrator-contracts

## Context

See `proposal.md` — Why. The relevant current state:

- The native contract is prose. `adapters/opencode/agents/opsx-orchestrator.md`,
  the hand-authored native agents, `core/plan-authoring.md`, and `AGENTS.md`
  state the stage set, tier precedence, gates, review convergence, split
  authority, and handoff rules. A unit test cannot dispatch a live model.
- Three existing fixtures already model part of that contract as pure,
  stdlib-only decisions, and their tests pair those decisions with prose
  checks: `convergence_fixture.py` (finding classes, fix-while-narrowing,
  sizing, coverage, field inventory, cost, stale status),
  `handoff_fixture.py` (real temporary git repository for content proof,
  plan-at-`HEAD`, local-only delivery, human-gate resolution), and
  `split_fixture.py` (authorization exactness, freeze, binding, ledger).
- Two areas have prose-only coverage: run-mode selection with the tier and
  stage set, and review-dispatch independence. Human-gate resolution exists but
  the dependency-gated stop is prose-only. The eight native agents are not
  asserted as a set.
- The generator and its parity tests (`test_generated_phase_agents.py`) cover
  the controller-round bodies; the six native hand-authored agents are outside
  that generator today. This change therefore checks them statically rather
  than assuming generated provenance they do not yet have.

## Goals / Non-Goals

**Goals**

- Every contract the plan's phase 1 change 1 pin list names has at least one
  executable assertion that fails when the behaviour is altered.
- The camera-ready baseline is deterministic, stdlib-only, offline, and
  independent of any installed OpenCode binary or live model.
- Later changes can prove "native semantics unchanged" by this suite passing
  unmodified, as `consolidate-native-agent-instruction-sources` requires.

**Non-Goals**

- Proving live model behaviour, prompt efficacy, or that a model obeys the
  prose.
- Replacing the existing prose assertions: they stay, because a missing
  paragraph is still a missing feature.
- Pinning file locations or wording that a later change is authorized to move
  (`consolidate-native-agent-instruction-sources` relocates bodies; change 4
  deletes `/opsx-ship`). Pinned assertions target decisions and the two
  artifact facts the plan names: the eight native roles and their permission and
  tool boundaries.

## Decisions

### D1. Model decisions in pure fixtures; assert artifacts separately

Two test kinds, kept separate:

- **Decision tests** call fixture functions with explicit inputs and assert the
  returned decision. No subprocess, no clock, no randomness, no network, no
  agent dispatch.
- **Artifact tests** read a fixed repository file and assert a structural fact
  (frontmatter block, tool list, role file present).

Alternative considered: a fake dispatch harness that simulates stages and
messages end to end. Rejected — the plan forbids a dispatch simulator, and a
simulator would encode a second implementation whose bugs become "evidence".
Alternative considered: only prose assertions. Rejected — a prose test passes
when the code changes but the paragraph does not, which is the exact failure
mode this node exists to prevent.

### D2. One new fixture for run mode, stage set, tier, ledger, and denial

`tests/adapters/run_mode_fixture.py` owns the decisions that are about a run's
shape rather than about findings, handoff, or splits:

- `select_mode(...)` — named-plan versus standalone from `PLAN`/`PLAN_PATH`
  presence and a `START_CHANGE`/`CHANGE` slug, plus `authors_change` (false in
  standalone mode) and the defects for an absent plan, an absent slug, and a
  request to author in standalone mode.
- `stages_for(tier)` — the `poc`/`phase` stage set, the author stage present
  only on a named plan, the release-only fresh `opsx-integration-auditor`, and
  no verification-only stage at `poc`/`phase`.
- `resolve_tier(...)` — node override, then invocation, then plan frontmatter,
  then `poc`, returning the recorded source.
- `tier_for_node(...)` — a node override applies to that node only; a resolved
  tier never lowers a mandatory gate or a human gate.
- `ledger_row(...)` — exactly the six fields `change`, `stage`, `dispatch`,
  `gate result`, `evidence path`, `next action`; a denied extra field; and
  `record_only_dispatch_allowed` is false.
- `denial_decision(...)` — one reformulation attempt, then the stage is reported
  unqualified; a third form is refused.

Why a new module rather than extending a fixture: none of the three existing
fixtures owns entry-mode or tier decisions, and folding them into the handoff
fixture would mix a git-backed protocol model with a pure decision model.
Why not a new test module only: the decisions need typed inputs and negative
cases, and the repository's convention is a fixture module plus a thin test
module.

### D3. Extend the existing fixtures where the decision already lives

- `handoff_fixture.py` gains plan dependency edges and a `dependency_gated_stop`
  built on `resolve_human_gates`/`human_gate_stop`. It answers: given the
  resolved gate set and a dependency map, does the orchestrator refuse to start
  a later change whose dependency is gated (including a chain where the gated
  change is not the immediate predecessor)? The existing git fixture already
  proves content proof, plan-at-`HEAD`, and local-only delivery; new cases
  cover the dependency rule and the archive-only stop explicitly.
- `convergence_fixture.py` gains `review_dispatch(...)`: the reviewer must be a
  fresh dispatch, must not be the writer, must not be a session the writer
  spawned, and a tree that moved after the frozen revision fails the review
  rather than being reviewed as current. Blocker identity and the closure/stop
  classes are already modelled; cases are added for `blocker_id` stability
  across a re-review (same identity, new wording) so the fixture cannot be
  satisfied by positional matching.
- `split_fixture.py` already models exactness, freeze-before-rehome, and
  `child_dispatched_before_bound`. Do not widen it; add explicit ordering cases
  in the test module that use its existing fields.
- `test_plan_orchestrator_contract.py` keeps its tier, stage-set, and
  release-audit prose checks and gains paired decision assertions from the new
  fixture, so the two artifacts cannot drift apart silently.

Why not duplicate: each existing fixture has a documented reason to exist and
already encodes adjacent requirements; duplicating them into a fourth fixture
would create two sources of truth for the same rule.

### D4. Static agent inventory as its own test module

`tests/adapters/test_native_agent_inventory.py` reads the eight hand-authored
native agent files and asserts:

- all eight exist: `opsx-orchestrator`, `opsx-change-writer`, `opsx-review`,
  `opsx-integration-auditor`, `opsx-repo-hygiene`, `opsx-split-materializer`,
  `opsx-implementer`, `opsx-archiver`;
- the current permission schema key `permission:`, never the retired
  `permissions:`;
- the boundary facts the plan already states: the orchestrator holds no edit or
  shell capability and allows `task`; the reviewer, auditor, and change writer
  are read-only in the way their bodies state; the split materializer is a
  writer that denies `task` and `question`;
- every agent's `tools`/permission block parses as YAML frontmatter with the
  frontmatter delimiters in the first lines.

Why a separate module: it is about installed artifacts, not decisions, and
later changes 5–7 will edit these files; a single module gives the inventory one
place to change. It does not duplicate `test_generated_phase_agents.py`, which
covers generated controller-round bodies and byte parity.

### D5. Pin semantics, not paragraphs, where a later change may move them

Assertions added by this change read the artifact only for facts the plan
declares stable (the eight role names, permission keys, tool boundaries). Stage
sets, tier precedence, gate resolution, review independence, blocker closure,
split ordering, archiver proof, delivery, ledger shape, and denial handling are
asserted through fixture decisions. Existing prose assertions remain; this
change adds decision coverage instead of rewriting them. This keeps
`consolidate-native-agent-instruction-sources` able to pass the suite unmodified
when it moves bodies, as its success parameters require.

## Pinned contracts and the failure each test detects

| # | Contract | Failure class detected | Where asserted |
|---|---|---|---|
| 1 | Standalone (`START_CHANGE`/`CHANGE` with no `PLAN`) versus named-plan mode; standalone consumes an already-authored change and never authors | Wrong entry route: a named plan treated as standalone, a standalone run authoring a change, or an absent plan/slug accepted | `run_mode_fixture.select_mode` + `test_run_mode_contract.py` |
| 2 | `poc`/`phase` stage set; author only on named plans; release adds a fresh `opsx-integration-auditor`; no verification-only stage at `poc`/`phase` | A stage added, dropped, or reordered; an author stage in standalone; an auditor at `poc`/`phase` | `run_mode_fixture.stages_for` in `test_run_mode_contract.py` and `test_plan_orchestrator_contract.py` |
| 3 | Tier precedence: node override, then invocation, then plan frontmatter, then `poc`, with the source recorded | Tier guessed, precedence inverted, source unrecorded | `run_mode_fixture.resolve_tier` in `test_run_mode_contract.py` and `test_plan_orchestrator_contract.py` |
| 4 | A node `**Acceptance:**` override applies to one node only and never lowers a mandatory gate or human gate | Node override leaking to sibling nodes; a tier quietly clearing a gate | `run_mode_fixture.tier_for_node` + `test_run_mode_contract.py` |
| 5 | Human-gate resolution: explicit `HUMAN_GATES` replaces the frontmatter list; unknown slug fails closed | Merge instead of replace; unknown slug silently ignored | existing `handoff_fixture.resolve_human_gates` + `test_plan_handoff_gate.py` |
| 6 | Dependency-gated stop: a later change whose dependency is gated is not started | Run advancing past a gate through a dependency chain | new `handoff_fixture.dependency_gated_stop` + `test_plan_handoff_gate.py` |
| 7 | Single-writer discipline and fresh independent review; a moving tree fails review | Reviewer is the writer or the writer's spawned session; review of a stale revision | new `convergence_fixture.review_dispatch` + `test_plan_convergence_controls.py` |
| 8 | Stable `blocker_id`; proper-subset closure with named closure evidence; stop on no shrink, new, renamed, split, or downgraded blocker | Positional matching, closure without evidence, silent continuation after a new blocker | existing `convergence_fixture.fix_while_narrowing` + added cases |
| 9 | Split authority exactness: parent, exact children, remapped dependencies, every obligation once, non-empty aggregate exit; freeze before rehome; no child dispatch before a clean committed bound revision with a verified graph | Orphaned/duplicated obligation, dropped predecessor, rehome before freeze, dispatch before binding | existing `split_fixture.validate_split` + ordering cases in `test_adaptive_plan_splitting.py` |
| 10 | Archiver explicit `IMPLEMENTATION_PATHS`, per-path content proof, plan proof at `HEAD`, archive-only stop | Empty implementation record, path-existence accepted as proof, wrong plan at `HEAD`, archive-only recorded as complete | existing `handoff_fixture` audit/`accepted_source_from_head` + `test_plan_handoff_gate.py` |
| 11 | Local-only delivery: no push, remote branch, pull request, or merge | A delivery rule that requires or permits an upstream | existing `handoff_fixture.delivery_state` + `test_plan_handoff_gate.py` |
| 12 | Bounded six-field ledger; no record-only writer dispatch | A seventh field, a dropped field, or a bookkeeping-only dispatch | `run_mode_fixture.ledger_row` + `test_run_mode_contract.py` |
| 13 | No numeric review or dispatch cap; wall-clock `BUDGET` is the only runaway guard | Reintroduced round/dispatch cap keyed into a decision | existing `convergence_fixture` API + `test_plan_convergence_controls.py` cases |
| 14 | Permission denial: one reformulation attempt, then the stage is reported unqualified | Infinite retry, a denial reported as a failed check, permission widening | `run_mode_fixture.denial_decision` + `test_run_mode_contract.py` |
| 15 | Static installed artifacts: the eight native roles, current permission key, tool boundaries | A missing role, a retired permission key, a widened tool grant | new `test_native_agent_inventory.py` |

A contract that does not apply is recorded as not applicable rather than
dropped: this change has no API, no page, no CLI surface of its own, no tenant
or authentication guard, and no cache, so those enumeration categories are
explicitly absent (see the test module docstrings).

## Risks / Trade-offs

- **Fixture drift.** A fixture can encode a decision the agent prose no longer
  states, so both pass while the two disagree. → Every decision carries the
  requirement phrase in its docstring, and the modules that already pair prose
  checks with fixture cases keep doing so; the fixture is not the sole record.
- **Over-pinning.** A later change is authorized to move bodies and delete
  routes. → Decision-level assertions plus only the stable artifact facts named
  by the plan; no paragraph text is added as a new dependency outside the
  existing prose tests.
- **False confidence.** Deterministic decisions are not live behaviour. →
  Design and each new module's docstring state the limit explicitly, and the
  plan's documentation/acceptance node owns live operator-run proof.
- **Suite time.** Fixtures are in-memory except the existing git fixture, which
  already builds temporary repositories. → Keep the new fixture pure; reuse the
  existing git fixture cases instead of adding repositories.

## Migration Plan

No deployment. Apply by adding fixtures and tests, then running both suites and
`openspec validate --all --strict`. Rollback is reverting this change's commit;
because no runtime or installed artifact changes, rollback has no operational
effect. Later changes consume the suite as-is and must not modify it to pass —
a needed modification is evidence that behaviour changed and must be reported,
not silenced.

## Open Questions

None that would change the approach or the task breakdown.
