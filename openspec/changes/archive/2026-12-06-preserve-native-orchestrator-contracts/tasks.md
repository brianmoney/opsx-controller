# Tasks: preserve-native-orchestrator-contracts

Tests and fixtures only. Every task is complete only when the named command runs
and its exit status is the one stated. Nothing under `openspec/specs/`,
`adapters/`, `core/`, `orchestrator/`, `scripts/`, or `lib/` is edited.

## 1. Run mode, stage set, tier, ledger, denial

- [x] 1.1 Create `tests/adapters/run_mode_fixture.py` with a pure
  `select_mode(plan=..., plan_path=..., start_change=..., change=...)` returning
  the mode (`named-plan` or `standalone`), the consumed change slug, an
  `authors_change` flag, and a fail-closed defect for an absent plan, an absent
  slug, or a standalone request to author. Add
  `tests/adapters/test_run_mode_contract.py` with cases for: a named plan,
  `START_CHANGE: <slug>`, `CHANGE: <slug>` with no plan, `PLAN: none` rejected as
  an input rather than treated as standalone, and standalone never authoring.
  Verify: `python3 -m unittest tests.adapters.test_run_mode_contract -v` exits
  zero and lists the mode-selection test ids.

- [x] 1.2 Add `stages_for(tier, mode)` to `run_mode_fixture.py` and cases
  asserting the `poc`/`phase` stage set (resolve, author, validate, implement,
  review, fix while narrowing, archive, handoff record, record), that author is
  present only on a named plan, that `release` adds exactly one fresh
  `opsx-integration-auditor`, and that no verification-only stage exists at
  `poc` or `phase`. Verify:
  `python3 -m unittest tests.adapters.test_run_mode_contract -v` exits zero and
  the run names a stage-set test.

- [x] 1.3 Add `resolve_tier(node_override, invocation, plan_acceptance)` and
  `tier_for_node(node, override, resolved)` to `run_mode_fixture.py`. Add cases
  for the precedence node override → invocation → plan frontmatter → `poc`, the
  recorded source, an override applying to one node only, and a resolved tier
  never clearing a mandatory gate or a human gate. Verify:
  `python3 -m unittest tests.adapters.test_run_mode_contract -v` exits zero and
  the run names a tier test.

- [x] 1.4 Add `LEDGER_FIELDS`, `ledger_row(...)`, and `denial_decision(...)` to
  `run_mode_fixture.py`. Add cases asserting exactly the six fields `change`,
  `stage`, `dispatch`, `gate result`, `evidence path`, `next action`; an extra
  or missing field rejected; `record_only_dispatch_allowed` false; and a
  permission denial that permits one reformulation, then reports the stage
  unqualified, and refuses a third form. Verify:
  `python3 -m unittest tests.adapters.test_run_mode_contract -v` exits zero and
  the run names the ledger and denial tests.

- [x] 1.5 Extend `tests/adapters/test_plan_orchestrator_contract.py` so its
  existing tier, stage-set, and release-audit prose tests are paired with
  `run_mode_fixture` decision assertions: the prose's ordered numbered stage list
  maps to the decided `poc`/`phase` sequence exactly (a reordered, added, or
  dropped stage fails), the release section specifies exactly one
  `opsx-integration-auditor` dispatch and the `poc`/`phase` list none, and the
  tier precedence matches with its recorded source. Keep the prose assertions in
  place; this is added coverage, not a replacement. Verify:
  `python3 -m unittest tests.adapters.test_plan_orchestrator_contract -v`
  exits zero and the run names both the prose and decision tests.

## 2. Human gates, dependency-gated stop, handoff proof, delivery

- [x] 2.1 Extend `tests/adapters/handoff_fixture.py` with explicit plan
  dependency edges and `dependency_gated_stop(resolution, plan_changes,
  dependencies, current)`. Add cases in
  `tests/adapters/test_plan_handoff_gate.py` proving that a later change whose
  immediate dependency is gated is not runnable, that a transitive gated
  dependency also blocks it, and that the record names the gated change and the
  resume instruction. Verify:
  `python3 -m unittest tests.adapters.test_plan_handoff_gate -v` exits zero and
  the run names the dependency-gate tests.

- [x] 2.2 Add human-gate resolution cases in
  `tests/adapters/test_plan_handoff_gate.py` using the existing
  `resolve_human_gates`: an explicit `HUMAN_GATES` value replaces rather than
  merges the frontmatter list, `"none"` clears it and is recorded verbatim, and
  an unknown slug returns `ok: false` with no gate set and no worker dispatch.
  Verify: `python3 -m unittest tests.adapters.test_plan_handoff_gate -v` exits
  zero and the run names the resolution tests.

- [x] 2.3 Add archiver proof cases in `tests/adapters/test_plan_handoff_gate.py`
  over the existing git fixture: a commit with an omitted or empty
  `IMPLEMENTATION_PATHS` while source differs fails; a path whose mode, type, or
  blob differs from the accepted tree fails even though the path exists; a named
  plan absent from `HEAD` or with different bytes blocks; and an archive-only
  commit is a stop, not completion. Verify:
  `python3 -m unittest tests.adapters.test_plan_handoff_gate -v` exits zero and
  the run names the content-proof and plan-at-`HEAD` tests.

- [x] 2.4 Add local-only delivery cases in
  `tests/adapters/test_plan_handoff_gate.py` using the existing
  `delivery_state`: a repository with no remote passes, an existing upstream is
  informational and changes no check, and no fixture or agent path exposes push,
  remote-branch, pull-request, or merge as a delivery step. Verify:
  `python3 -m unittest tests.adapters.test_plan_handoff_gate -v` exits zero and
  the run names the local-only tests.

## 3. Review independence and blocker identity

- [x] 3.1 Add `review_dispatch(...)` to `tests/adapters/convergence_fixture.py`
  returning whether a reviewer dispatch is acceptable from the writer identity,
  the reviewing session, whether the writer spawned it, the reviewer-session
  history of earlier rounds, and the frozen versus current tree identity. Add
  cases in `tests/adapters/test_plan_convergence_controls.py` for: a
  writer-as-reviewer refused, a writer-spawned session refused, a fresh
  independent dispatch accepted, a tree that moved after the frozen revision
  failing the review instead of being reviewed as current, a fresh reviewer
  accepted on round 2, the same reviewer session reused on round 2 refused, and
  round 1 accepted with no prior reviewer identity. Verify:
  `python3 -m unittest tests.adapters.test_plan_convergence_controls -v` exits
  zero and the run names the review-independence tests.

- [x] 3.2 Add blocker-identity cases in
  `tests/adapters/test_plan_convergence_controls.py`: two findings with the same
  `blocker_id` and materially different text keep identity and still count as
  present; a different `blocker_id` with identical text is a different blocker;
  a proper subset requires closure evidence naming how each closed blocker was
  proved closed; no shrink, a new id, a renamed id, a split id, and a downgraded
  severity each stop. `ReviewFinding` carries an optional `text` (default empty)
  that is excluded from identity, and `finding_identity`/`same_blocker` key on
  `blocker_id` alone. Verify:
  `python3 -m unittest tests.adapters.test_plan_convergence_controls -v` exits
  zero and the run names the blocker-identity tests.

## 4. Split exactness and freeze ordering

- [x] 4.1 Add cases in `tests/adapters/test_adaptive_plan_splitting.py` using the
  existing `split_fixture` fields: an obligation assigned to two children and an
  orphaned obligation are both refused; a dropped predecessor and a wrong child
  dependency set are refused; an empty aggregate exit is refused; a dirty
  candidate with no freeze, a freeze with no path hash, and a rehome of an
  unhashed path are refused; `child_dispatched_before_bound` is refused; and a
  bound revision with the verified child/edge set is accepted. Verify:
  `python3 -m unittest tests.adapters.test_adaptive_plan_splitting -v` exits
  zero and the run names the exactness and ordering tests.

## 5. Static installed artifacts and the no-cap rule

- [x] 5.1 Create `tests/adapters/test_native_agent_inventory.py` asserting the
  eight native agent files exist under `adapters/opencode/agents/`
  (`opsx-orchestrator`, `opsx-change-writer`, `opsx-review`,
  `opsx-integration-auditor`, `opsx-repo-hygiene`, `opsx-split-materializer`,
  `opsx-implementer`, `opsx-archiver`), that each opens with a frontmatter block
  delimited in the first lines whose `description`, `mode`, `model`, `variant`,
  and `permission` fields resolve with the test module's own structural
  frontmatter reader (`_parse_mapping`), that the current `permission:` key is
  used and `permissions:` is absent, that the orchestrator's block holds no edit
  or shell capability and allows `task`, and that the split materializer denies
  `task` and `question`. This is a structural reader, **not** a strict-YAML parse,
  and it does not invoke the shipped OpenCode client or its reader; proving
  client-reader resolution is out of scope here. Exactly one role file is a known
  strict-YAML exception: `opsx-split-materializer` has an unquoted one-line
  `description` containing `': '`, documented in the test and pinned as the sole
  entry of `KNOWN_PLAIN_SCALAR_INDICATORS`; a test asserts the exception names
  exactly that one role file and fails if a second file regresses. Quoting that
  description is owned by `consolidate-native-agent-instruction-sources`, not
  this change. Verify:
  `python3 -m unittest tests.adapters.test_native_agent_inventory -v`
  exits zero and the run names the inventory tests.

- [x] 5.2 Add a no-numeric-cap case in
  `tests/adapters/test_plan_convergence_controls.py` (or the run-mode module if
  it fits better there) asserting the pinned decision models expose no round,
  dispatch, or corrective cap input, and that the wall-clock `BUDGET` remains
  the sole runaway guard named by the contract. Assert that
  `fix_while_narrowing` (and every other pinned decision entry point) has no
  cap, round-count, or retry-budget parameter in its signature, while leaving
  its existing policy arguments — `previous_blocking`, `findings`, `closure`,
  `tier`, `change`, `authorization`, and `outside_accepted` — unchanged. Do not
  narrow or rewrite the fixture API: 15 call sites in
  `tests/adapters/test_plan_convergence_controls.py` plus a reference-document
  check in `test_adaptive_plan_splitting.py` depend on it. Verify:
  `python3 -m unittest tests.adapters.test_plan_convergence_controls -v` exits
  zero and the run names the no-cap test.

## 6. Full verification

- [x] 6.1 Run `python3 -m unittest discover -t . -s tests` from the repository
  root; confirm exit status 0 and that the run includes the new and extended
  modules. Verify: the command exit status is 0 and the tail reports `OK`.

- [x] 6.2 Run `node tests/opencode/test-opsx-usage-emitter.js` from the
  repository root; confirm exit status 0. Verify: the command exits 0 with its
  success output.

- [x] 6.3 Run `openspec validate preserve-native-orchestrator-contracts --strict`
  and `openspec validate --all --strict`; confirm both exit 0, with
  `skip_specs` accepted and no spec delta required. Verify: both commands exit 0
  and print a pass for this change and the corpus.

- [x] 6.4 Confirm tests-only scope. Run
  `git diff --name-only HEAD -- openspec/specs adapters core orchestrator scripts lib install.sh`
  and confirm the output is empty; run `git status --short` and confirm the only
  changed paths are this change's artifacts and files under `tests/adapters/`
  (the untracked plan is operator-owned preparation, not this change's output).
  Verify: both commands run and the path sets match this statement.
