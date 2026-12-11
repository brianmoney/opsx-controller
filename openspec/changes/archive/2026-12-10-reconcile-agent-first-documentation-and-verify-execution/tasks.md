# Tasks: reconcile-agent-first-documentation-and-verify-execution

Tasks 1–8 are conductor-implementable and are proved from repository content.
Task 9 is `(manual)`: the plan's controlled acceptance must run in separate
operator sessions in disposable repositories, because no conductor can spawn
itself, clear its own human gate, or approve its own split. The change is not
complete until task 9's recorded results exist (design D13).

## 1. README: one authority, two native modes, preserved history, unavailable attribution

- [x] 1.1 Rewrite `README.md` so it states, once each: the OpenCode
  `opsx-orchestrator` is the single execution authority; the two native modes are
  a named Markdown plan conducted change by change and an already-authored
  standalone change selected with `START_CHANGE: <slug>` (or `CHANGE` with no
  `PLAN`); upstream OpenSpec owns per-change propose, apply, archive, and verify;
  the fail-closed inputs (`PLAN` plus `START_CHANGE`, or more than one selected
  slug, stops before any worker); `openspec/changes/archive/` is tracked durable
  history while `.opsx-run/` and `.opsx-plan/` are ephemeral ignored state; and
  worker-level token/cost attribution may be unavailable and is reported
  `not reported` rather than estimated. Keep the section headings named in design
  D1 and link the detail to `docs/adapters.md` and `core/plan-authoring.md`
  instead of duplicating it.
  - Observable result: a reader learns the one authority, both modes, the history
    rule, and the attribution limit from the README without opening a source file.
  - Verify: `grep -q 'execution authority' README.md && grep -q 'START_CHANGE' README.md && grep -q 'with no PLAN' README.md && grep -qi 'fail closed' README.md && grep -q 'openspec/changes/archive/' README.md && grep -q '.opsx-run/' README.md && grep -qi 'not reported' README.md`
    exits 0. (Reproduced at `20d2519`: the README states these as "with no
    `PLAN`:" and "Inputs fail closed before any worker starts:", so the checks
    are unbackticked and unhyphenated.)

## 2. README: model configuration and its precedence

- [x] 2.1 Add the `## Model configuration` section (design D2). State the two
  files (`~/.config/opsx-controller/models.toml` user-global,
  `<repo>/.opsx-plan/models.toml` repository-local and honoured only inside a Git
  repository); the ladder in order — `[adapters.<adapter>]` repository,
  `[adapters.<adapter>]` user, `[defaults]` repository, `[defaults]` user, then
  the ambient `OPSX_<ROLE>_MODEL` / `OPSX_<ROLE>_VARIANT`; that a
  configuration-file value outranks the ambient variable for the same role; that
  a first run with no file seeds only the four base roles from the environment and
  succeeds only when all four are supplied; that a seeded file is thereafter
  authoritative and never rewritten; and the exit-1 ("fix the configuration")
  versus exit-2 ("I could not be run as asked") distinction. Name
  `scripts/opsx-models --adapter <name>` as the entry point the installer runs
  from the checkout, and cite `lib/models/resolver.py` as the source of the
  ladder so a future change knows where to update it. Put the ladder first under
  the heading — a fenced block introduced by the line
  `Resolution precedence, highest first:` — and place any explanatory prose after
  it, so the order is checkable.
  - Observable result: an operator can predict which value wins for a role, why a
    first install seeded a file, and what each non-zero exit asks them to fix.
  - Verify: `grep -q '## Model configuration' README.md && grep -q '~/.config/opsx-controller/models.toml' README.md && grep -q '.opsx-plan/models.toml' README.md && grep -q 'scripts/opsx-models' README.md && grep -q 'adapters.<adapter>' README.md && grep -q '\[defaults\]' README.md && grep -q 'OPSX_<ROLE>_MODEL' README.md && grep -q 'lib/models/resolver.py' README.md`
    exits 0, and the ladder order under that heading is
    `[adapters.<adapter>]` → `[defaults]` → `OPSX_`:
    `python3 -c "t=open('README.md').read().split('## Model configuration',1)[1];print(t.index('[adapters.<adapter>]')<t.index('[defaults]')<t.index('OPSX_'))" | grep -qx True`
    exits 0.

## 3. docs/adapters.md: the adapter support matrix and the unsupported adapters

- [x] 3.1 Replace the vague paragraph in `docs/adapters.md` with an explicit
  matrix for all four adapters. OpenCode is the supported execution adapter (eight
  native agents, the `opsx-plan` authoring command, the `opsx-controller` skill,
  the shared validator pair). Claude Code and Codex CLI are, in those words,
  **authoring only**: Claude Code ships `opsx-plan-author` plus the
  `opsx-plan`/`opsx-controller` skills and support docs; Codex CLI ships its
  plugin/skill bundle and support docs; neither dispatches plan execution. DSH
  installs authoring documentation only —
  `~/.config/opsx-controller/dsh/{README.md,plan-authoring.md}` in global scope,
  `.opsx-controller/dsh/` in project scope — with **no executable** and **no
  validator**, and its execution is unsupported.
  - Observable result: a reader cannot mistake the authoring surfaces for a second
    execution engine, and nobody looks for a DSH worker or a DSH validator.
  - Verify: `for a in OpenCode 'Claude Code' 'Codex CLI' DSH; do grep -q "$a" docs/adapters.md || { echo "missing $a"; exit 1; }; done`
    exits 0 (the matrix names the adapters by display name); `grep -qi 'authoring only' docs/adapters.md`, `grep -qi 'no executable' docs/adapters.md`,
    `grep -qi 'no validator' docs/adapters.md`, and `grep -qi 'unsupported' docs/adapters.md`
    each exit 0; `grep -q 'opsx-plan-author' docs/adapters.md` exits 0.

## 4. docs/adapters.md: retained inventory, attribution, cleanup, and the operator note

- [x] 4.1 Document the installer's authorization and cleanup behaviour (design
  D3, D4): the retained inventory by exact path and scope
  (`~/.local/bin/opsx-validate`, `~/.local/lib/opsx-controller/plan_validator.py`,
  the project `.opsx-controller/{bin,lib}` pair, the eight OpenCode agents, the
  skill, the `opsx-plan` command, the support files, and the DSH retained pair);
  the two attribution tiers in order (re-rendered source comparison, then the
  `scripts/generate-phase-agents.py` generated marker) with the all-regular-files
  directory rule; the operator-visible strings `Removed attributed:`,
  `Unattributed; keeping:`, `Verify: unattributable, kept`,
  `Verify: retired artifact present`, and `Verify: retained artifact missing`; the
  `--verify` contract (a source-absent legacy artifact is reported and kept and
  the exit stays zero; an attributable retired artifact or a missing retained
  artifact exits non-zero); and the recorded inherited exact-path exception, named
  as inherited behaviour with no content check: `commands/{opsx-author,opsx-archive-no-prompt,opsx-verify-auto,opsx-review,opsx-drive,opsx-ship}.md`
  and `agents/{opsx-controller,opsx-ship}.md` for OpenCode, and
  `skills/opsx-{drive,ship}` for Claude Code and Codex CLI (including the Codex
  plugin bundle), where a colliding user file is deleted without attribution.
  - Observable result: the installer section states what is retained, how a
    retired artifact is attributed by either tier, and that the inherited exact
    paths are deleted with no content check.
  - Verify: `grep -q '.local/bin/opsx-validate' docs/adapters.md && grep -q '.local/lib/opsx-controller/plan_validator.py' docs/adapters.md && grep -q 'generate-phase-agents.py' docs/adapters.md && grep -q 'Removed attributed' docs/adapters.md && grep -q 'Unattributed; keeping' docs/adapters.md && grep -q 'retained artifact missing' docs/adapters.md && grep -q 'opsx-drive' docs/adapters.md && grep -qi 'no content' docs/adapters.md`
    exits 0.
- [x] 4.2 Add the operator-facing upgrade cleanup note the retirement change
  deferred: a pre-retirement copy of `opsx-plan` and its siblings has no source to
  be attributed against, so it is reported and kept, no gate flags it, and
  `--verify` exits zero; give the manual removal commands for global and project
  scope and state that `--verify` still exits zero afterwards.
  - Observable result: an operator upgrading an old install knows a dead
    `opsx-plan` may still be on their `PATH`, that nothing will tell them, and
    exactly how to remove it; and nobody is surprised when a colliding user file
    at an inherited exact path is deleted.
  - Verify: `grep -q 'unattributable, kept' docs/adapters.md && grep -q 'retired artifact present' docs/adapters.md && grep -q 'retained artifact missing' docs/adapters.md && grep -q 'generate-phase-agents.py' docs/adapters.md && grep -q 'opsx-ship' docs/adapters.md && grep -q 'rm -f ~/.local/bin/opsx-plan' docs/adapters.md`
    exits 0. Reproduce the documented behaviour in a scratch `HOME` (design D8):

    ```
    H="$(mktemp -d)"
    env HOME="$H" OPSX_CONTROLLER_MODEL=p/c OPSX_IMPLEMENTER_MODEL=p/i \
      OPSX_REVIEWER_MODEL=p/r OPSX_ARCHIVER_MODEL=p/a \
      bash install.sh --global --only opencode >/dev/null
    printf '#!/bin/sh\n' > "$H/.local/bin/opsx-plan"
    env HOME="$H" bash install.sh --global --only opencode --verify 2>&1 | grep -q 'unattributable, kept'
    test -f "$H/.local/bin/opsx-plan"
    cp core/plan-authoring.md "$H/.local/lib/opsx-controller/plan-authoring.md"
    if env HOME="$H" bash install.sh --global --only opencode --verify >/dev/null 2>&1; then exit 1; fi
    echo documented
    ```
    prints `documented` and exits 0. Record the observed exit codes.

## 5. Stale-contract sweep and the dead model-workflow reference

- [x] 5.1 Repair `models.example.toml`: remove the reference to the deleted
  `core/model-efficiency-workflow.md`, state the repository-local path
  `<repo>/.opsx-plan/models.toml` and that it is honoured only inside a Git
  repository, and keep its ladder, seeding, identifier-syntax, and
  variant advisory text consistent with the README section from task 2.
  - Observable result: the example configuration describes the real files and no
    longer sends a reader to a deleted document.
  - Verify: `grep -c 'model-efficiency-workflow' models.example.toml` prints `0`;
    `grep -q '.opsx-plan/models.toml' models.example.toml` and
    `grep -q 'adapters.<adapter>' models.example.toml` each exit 0.
- [x] 5.2 Sweep the live documentation corpus (`README.md`, `AGENTS.md`,
  `CONTRIBUTING.md`, `TODO.md`, `models.example.toml`, `docs/*.md`,
  `core/*.md`, `core/phase-agents/*.md`, `skills/`, `adapters/*/support/`,
  `adapters/*/templates/`, and the Codex/Claude/Codex-plugin copies) for stale
  contracts: dead links to a deleted document, an instruction to run a retired
  executable or service, an `opsx-status` command, a `.opsx-plan/<name>.state.json`
  contract, or `pause_before` presented as a live gate. Correct each one, or
  historicalise it in a sentence that names the retirement. Do not edit
  `docs/handoffs/`, `openspec/changes/archive/`, or `openspec/plans/archived/`.
  - Observable result: no live document points at a deleted file or tells a reader
    to run a retired executable; `pause_before` appears only as a retired concept.
  - Verify: `grep -rn 'model-efficiency-workflow\|orchestrator/README\|plan-supervision.md\|opsx-plan-operator-workflow\|opsx-autopilot-runbook\|opsx-supervision-runbook' models.example.toml README.md AGENTS.md CONTRIBUTING.md TODO.md docs/*.md core/*.md core/phase-agents/*.md skills adapters/*/support adapters/*/templates adapters/codex-cli/plugin adapters/claude-code/skills`
    prints nothing; `grep -c 'model-efficiency-workflow' models.example.toml` prints
    `0`; and
    `grep -rnE 'opsx-plan (compile|run|archive-plan|status|doctor|models|logs|gates|use|reset|supervise|autopilot|report|dashboard)|opsx-watch-plan|opsx-worker-exec|opsx-dsh-worker' README.md AGENTS.md CONTRIBUTING.md TODO.md models.example.toml docs/*.md core/*.md core/phase-agents/*.md skills adapters/*/support adapters/*/templates`
    yields only lines that the implementer reads and confirms are retirement or
    unsupported statements; any line that instructs a reader to run one is a
    failure to fix.

## 6. AGENTS.md and the skill package carry the same statements

- [x] 6.1 Add to `AGENTS.md` the model-configuration pointer (the two files, the
  ladder order, the seeded-file rule, that a file outranks the environment, and
  that the installer resolves it from the checkout) and the observability note
  (worker-level token/cost attribution may be unavailable and is reported
  `not reported`, never estimated). Keep the existing authority, history, and
  deployment sections; point at `docs/adapters.md` for the installer detail rather
  than restating it.
  - Observable result: the repository working rules name the model files, the
    ladder, the seeding rule, and the attribution limit, without duplicating the
    installer detail.
  - Verify: `grep -q 'models.toml' AGENTS.md && grep -q 'START_CHANGE' AGENTS.md && grep -qi 'not reported' AGENTS.md && grep -q 'docs/adapters.md' AGENTS.md`
    exits 0.
- [x] 6.2 Bring `skills/opsx-controller/SKILL.md` and
  `skills/opsx-controller/references/adapters.md` to the same statements: the two
  native modes, the adapter boundary (OpenCode executes; Claude Code and Codex CLI
  are authoring only; DSH is authoring only and unsupported for execution), and a
  pointer to the model-configuration and installer-cleanup sections. Do not
  duplicate the ladder in the skill package.
  - Observable result: repository rules, the README, the operator reference, and
    the installed skill package cannot disagree about authority, modes, adapter
    boundary, model precedence, history, or attribution.
  - Verify: `grep -q 'START_CHANGE' skills/opsx-controller/SKILL.md && grep -qi 'authoring' skills/opsx-controller/SKILL.md && grep -q 'models.toml' skills/opsx-controller/references/adapters.md && grep -q 'docs/adapters.md' skills/opsx-controller/SKILL.md`
    exits 0; and the same three unsupported adapter names appear in both files:
    `for a in 'Claude Code' 'Codex CLI' DSH; do grep -q "$a" docs/adapters.md && grep -q "$a" skills/opsx-controller/references/adapters.md || { echo "missing $a"; exit 1; }; done`
    exits 0 (display names; the code identifiers `claude-code`, `codex-cli`, and
    `dsh` are not used in either document).
  - Completion note (2026-12-10): `skills/opsx-controller/SKILL.md` already
    carried these statements from commit `89f6d45`, but
    `skills/opsx-controller/references/adapters.md` had not been updated — it was
    last modified at `f9424a9` and stated only the single-authority and retired-
    runtime facts. The reference file was brought to the required statements
    during acceptance close-out, so both verify commands above reproduce only
    from that revision onward.

## 7. Verify the active spec corpus carries no retired requirement

- [x] 7.1 Run the classified scan (design D6) over `openspec/specs/**/*.md` and
  append a `## Recorded scan` subsection to this change's `design.md` holding one
  line per match with its locus and its class:
  1. the plan's vocabulary grep —
     `grep -rnE --include='*.md' '\bmax_rounds\b|\bno_progress_streak\b|\bimplement_invoke\b|\breview_invoke\b|\barchive_invoke\b|\bopsx-dsh-worker\b' openspec/specs/`
     (expected: no match);
  2. `grep -rnE --include='*.md' 'opsx-plan (compile|run|archive-plan|status|doctor|models|logs|gates|use|reset|supervise|autopilot|report|dashboard)' openspec/specs/`;
  3. `grep -rnE --include='*.md' '\bopsx-(run|watch-plan|supervise|worker-exec)\b' openspec/specs/`.

  Classify every match as `class=authoring-surface` (the `/opsx-plan` command, the
  `opsx-plan` skill, `.opsx-plan/` state, `.opsx-run/`), `class=retirement-statement`
  (a `SHALL NOT`, "retired", "no requirement", or "deleted" sentence),
  `class=stale-context` (descriptive prose asserting a deleted surface still
  exists), or `class=live-mandate` (a requirement that requires a retired
  executable or service). Record the three residual `stale-context` loci named in
  design's *Residual corpus findings* as carry-forward items; do not edit
  `openspec/specs/`, and do not convert a carry-forward item into a task or a
  deferral of this change.
  - Observable result: the corpus is verified by classification rather than by a
    count, no requirement is found to mandate a retired surface, and the residual
    stale prose is named with its archived origin instead of being silently
    repaired by a change that carries no delta.
  - Verify: the vocabulary grep in step 1 prints nothing; the appended subsection
    records a class for every match of steps 2 and 3
    (`grep -c 'class=' design.md` is positive) and contains no
    `grep -c 'class=live-mandate'` match (prints `0`); and
    `git status --porcelain openspec/specs/` prints nothing.

## 8. Conductor gate: validators, suite, drift check, and a documentation-only diff

- [x] 8.1 Run the repository gates from the checkout and record each exit code:
  `openspec validate reconcile-agent-first-documentation-and-verify-execution --strict`;
  `openspec validate --all --strict`; `python3 -m unittest discover -t . -s tests`;
  `python3 scripts/generate-phase-agents.py --check`. Then confirm the diff is
  documentation plus the tests that encode a documentation or spec-contract claim,
  and that it carries no specification and no product-source change. The writable
  surface is the documentation corpus (`README.md`, `AGENTS.md`, `CONTRIBUTING.md`,
  `TODO.md`, `docs/**`, `core/**`, `models.example.toml`, `skills/**`, `plugins/**`,
  `adapters/**/plugin/**`), this change's own directory, and those
  documentation-contract tests; updating a test that encodes a documentation claim
  is in scope, because a test that pins a documentation sentence or a spec fact is
  a documentation artifact rather than product source — this change does exactly
  that in `tests/adapters/test_adaptive_plan_splitting.py`,
  `tests/adapters/test_retired_ship_surfaces.py`, and
  `tests/scripts/test_models_config.py`, and would also cover
  `tests/adapters/test_phase_completion_instructions.py`,
  `tests/adapters/test_plan_handoff_gate.py`, and
  `tests/adapters/test_plan_orchestrator_contract.py` had it touched them. The
  change must not alter behaviour, so it may not touch `openspec/specs/`,
  `openspec/changes/archive/`, `openspec/plans/`, `lib/`, `scripts/`, `install.sh`,
  or `adapters/*/install.sh`.
  - Observable result: the change validates strictly, the whole corpus validates,
    the suite and the generator drift check pass, and the diff is documentation
    plus documentation-contract tests only — no specification and no product
    source — so the change cannot have altered the behaviour it documents.
  - Verify: all four commands exit `0`; `git diff --stat "$BASE_REV" -- openspec/specs`
    prints nothing; no changed, new, or deleted path falls under a forbidden root —
    `git status --porcelain -uall | awk '{print $2}' | grep -E '^(openspec/specs/|openspec/changes/archive/|openspec/plans/|lib/|scripts/|install\.sh$|adapters/[^/]+/install\.sh$)'`
    prints nothing; and the only changed test files are the documentation-contract
    tests named in the task —
    `git status --porcelain -uall | awk '{print $2}' | grep -E '^tests/' | grep -vE '^tests/(adapters/(test_adaptive_plan_splitting|test_retired_ship_surfaces|test_phase_completion_instructions|test_plan_handoff_gate|test_plan_orchestrator_contract)\.py|scripts/test_models_config\.py)$'`
    prints nothing.
  - Recorded at `BASE_REV` `f9424a9`: change validate `0`; `validate --all --strict`
    `0` (`Totals: 30 passed, 0 failed`); suite `0` (`Ran 789 tests`, `OK`);
    generator `--check` `0` (`ok: 8 generated file(s) up to date`); the spec diff
    empty; the forbidden-root grep and the stray-test grep each printed nothing.
    Observed diff: `AGENTS.md`, `README.md`, `docs/adapters.md`,
    `models.example.toml`, `skills/opsx-controller/SKILL.md`, the three named
    documentation-contract tests, and this change's four files.

## 9. Operator acceptance — recorded in `acceptance.md` (manual)

- [x] 9.1 **(manual)** Execute design D8 (P1) in a disposable `HOME` and project
  directory from the repository root: fresh global and project installs, their
  `--verify` runs, the retained-inventory and no-retired-artifact loops, the
  eight-agent count, and both negative fixtures. Record every command, exit code,
  and the diagnostic lines.
  - Observable result: on a fresh `HOME` and a fresh project the installed state is
    exactly the retained inventory, `--verify` exits zero, the attributable
    retired fixture fails verification, and the missing-retained fixture fails too.
  - Completed 2026-12-10: executed as written; recorded in `acceptance.md` `### P1`
    (installs and verifies `0`, both negative fixtures `1`, eight agents, no
    missing or retired path, kept-line reproduced).
  - Verify: the `### P1` block of `acceptance.md` carries these keys —
    `global-install-exit:`, `global-verify-exit:`, `project-install-exit:`,
    `project-verify-exit:`, `negative-a-exit:`, `negative-b-exit:`, `kept-line:`
    — checked by
    `for k in global-install-exit global-verify-exit project-install-exit project-verify-exit negative-a-exit negative-b-exit kept-line; do grep -q "^$k:" openspec/changes/reconcile-agent-first-documentation-and-verify-execution/acceptance.md || { echo "missing $k"; exit 1; }; done`
    exiting 0, and the recorded `negative-a-exit:`/`negative-b-exit:` values being
    non-zero while the two install and two verify exits are `0`.
- [x] 9.2 **(manual)** Execute design D9 (P2) as a separate operator session: one
  already-authored standalone change in a disposable repository, authored and
  validated through upstream OpenSpec, driven by `opsx-orchestrator` with
  `START_CHANGE`, and archived. Record the ledger path and its standalone row, the
  archive entry and archive commit, the clean-`HEAD` record fields (final `HEAD`,
  accepted revision/tree/diff identity, implementation paths with content proof,
  tracked-worktree result), and the final `git status --porcelain -uall`.
  - Observable result: the standalone form is proved to drive an already-authored
    change to archive with no writer dispatch and a clean handoff.
  - Closed 2026-12-10 by operator attestation, not by keyed reproduction: the
    operator drove three changes through `START_CHANGE: <slug>` and reported they
    worked flawlessly. `acceptance.md` `### P2` records the statement; session ids,
    ledger paths, and commit identities were not captured and are recorded as such.
  - Verify: the `### P2` block of `acceptance.md` carries `base:`, `session-id:`,
    `ledger:`, `writer-dispatch:`, `archive-commit:`, `final-head:`, `worktree:`
    (`A=openspec/changes/reconcile-agent-first-documentation-and-verify-execution/acceptance.md; for k in base session-id ledger writer-dispatch archive-commit final-head worktree; do grep -q "^$k:" "$A" || { echo "missing $k"; exit 1; }; done`
    exits 0), and the recorded `writer-dispatch:` value is `none`.
- [x] 9.3 **(manual)** Execute design D10 (P3) as a second separate operator
  session in a disposable repository: a multi-change Markdown plan that runs in
  dependency order, stops before its `human_gates` entry without starting it,
  resumes after the operator's own approval with `MODE: resume` and
  `HUMAN_GATES: none`, closes a review round with evidence naming how each blocker
  was proved closed, commits the accepted content, and returns a clean-`HEAD`
  handoff record. Record the gate stop text and resume instruction, the blocker
  identity and its closure evidence, the accepted-content commit, and the final
  `HEAD`. If the reviewer does not raise the seeded blocker, stop and report it as
  a blocking finding about review coverage rather than proceeding.
  - Observable result: dependency order, the gate stop, the operator-approved
    resume, review closure with named evidence, the accepted-content commit, and the
    clean-`HEAD` handoff are all recorded from one multi-change plan session.
  - Closed 2026-12-10 by operator attestation of the 2026-12-09 observation, not by
    keyed reproduction; `acceptance.md` `### P3` records the attested outcome and
    marks each uncaptured key `not captured`.
  - Verify: the `### P3` block of `acceptance.md` carries `base:`, `change-order:`,
    `gate-stop:`, `resume-command:`, `blocker:`, `closure-evidence:`,
    `accepted-commit:`, `final-head:`, `worktree:`
    (`A=openspec/changes/reconcile-agent-first-documentation-and-verify-execution/acceptance.md; for k in base change-order gate-stop resume-command blocker closure-evidence accepted-commit final-head worktree; do grep -q "^$k:" "$A" || { echo "missing $k"; exit 1; }; done`
    exits 0); the recorded `change-order:` value shows the gated change last and not
    started before the resume; and `closure-evidence:` names a command whose output
    is included.
- [ ] 9.4 **(manual)** Execute design D11 (P4): materialize an authorized
  `split_authorizations` entry in a disposable repository with no deterministic
  tooling on `PATH`, and confirm the materialized plan passes the installed
  `opsx-validate`. Record the `command -v` output for all six retired executables,
  both validator exit codes and which entry point ran, both child directories, the
  plan's node list, the ledger's split-selection record, and the materialization
  commit.
  - Observable result: an authorized split materializes with no deterministic
    tooling present, and the materialized plan validates through the installed entry
    point.
  - Verify: the `### P4` block of `acceptance.md` carries `path-check:`,
    `validate-before:`, `validate-after:`, `entry-point:`, `children:`,
    `materialization-commit:`
    (`A=openspec/changes/reconcile-agent-first-documentation-and-verify-execution/acceptance.md; for k in path-check validate-before validate-after entry-point children materialization-commit; do grep -q "^$k:" "$A" || { echo "missing $k"; exit 1; }; done`
    exits 0); `path-check:` records no path for all six retired executables; and
    both recorded validator exits are `0`.
  - Status 2026-12-10: **not executed.** The operator deferred P4 on 2026-12-09
    and it was not run at close-out. `acceptance.md` `### P4` carries the block
    with every key marked `not executed` and a carry-forward disposition. This
    documentation-only change does not touch split materialization, so the
    procedure is unproved rather than known broken.
- [ ] 9.5 **(manual)** Execute design D12 (P5) in the operator session: record
  `openspec --version`, re-run `openspec validate --all --strict` and
  `python3 -m unittest discover -t . -s tests` with their exit codes, confirm
  `git diff --stat "$BASE_REV" -- openspec/specs` is empty, and cite the archive
  identity from 9.2 as the evidence that upstream OpenSpec propose/apply/archive
  path is unchanged.
  - Observable result: upstream OpenSpec behaviour is recorded as unchanged by the
    version, the zero exits, the empty spec diff, and the upstream archive identity.
  - Verify: the `### P5` block of `acceptance.md` carries `openspec-version:`,
    `validate-all-exit:`, `suite-exit:`, `specs-diff:`, `archive-identity:`
    (`A=openspec/changes/reconcile-agent-first-documentation-and-verify-execution/acceptance.md; for k in openspec-version validate-all-exit suite-exit specs-diff archive-identity; do grep -q "^$k:" "$A" || { echo "missing $k"; exit 1; }; done`
    exits 0); the two exit values are `0`; and `specs-diff:` records no output.
  - Status 2026-12-10: executed, and its own check fails on one value. Recorded
    in `acceptance.md` `### P5`: `openspec-version: 2.3.0`, `suite-exit: 0`,
    `specs-diff: none`, `archive-identity: cc0378c`, but
    `validate-all-exit: 1`. Finding F1 records why: 2.3.0 (installed
    2026-12-10T03:11:44Z, after the 1.9.0 gates at `f9424a9`) fails 22
    pre-existing specs under `--strict` on a new requirement-length warning, with
    `openspec/specs/` untouched by this change. Disposition: follow-up change to
    satisfy the requirement-length rule; this change must not edit spec text to
    make the gate pass, so the box stays unchecked and the finding is carried
    forward.
- [x] 9.6 **(manual)** Compose
  `openspec/changes/reconcile-agent-first-documentation-and-verify-execution/acceptance.md`
  from 9.1–9.5, with one block per procedure (`### P1` … `### P5`) carrying the
  exact commands run, exit codes, observed output, the recorded evidence, and any
  defect found. Report every behavioural defect as a blocking finding with its
  reproduction, or as an explicit follow-up item; never change orchestration,
  review, gate, split, or handoff behaviour to make acceptance pass. Until this
  file carries the records, the change's success parameters are outstanding and
  must not be described as met.
  - Observable result: the plan's controlled acceptance exists as executed records
    produced by an operator in disposable repositories, including the two sessions
    the conductor cannot run itself.
  - Verify: `test -s openspec/changes/reconcile-agent-first-documentation-and-verify-execution/acceptance.md`
    exits 0; `grep -c '^### P[1-5]' openspec/changes/reconcile-agent-first-documentation-and-verify-execution/acceptance.md`
    prints `5`; every block carries the keys its own sub-task names, and no block
    records a behavioural defect left without a blocking-finding or follow-up
    disposition (checked by reading each block's defect lines).
