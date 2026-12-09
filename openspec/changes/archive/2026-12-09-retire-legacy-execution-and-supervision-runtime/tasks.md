# Tasks: retire-legacy-execution-and-supervision-runtime

## 1. Retired-inventory decision in the shared installer helper

- [x] 1.1 Apply design D1 in `lib/install-common.sh`. Delete the ten
  `OPSX_RETIRED_SOURCE_*` / `OPSX_RETIRED_DIRECTORY_*` mappings per scope whose
  repository source this change deletes (`.local/bin/opsx-{plan,run,watch-plan,supervise,worker-exec,dsh-worker}`,
  `lib/orchestrator`, `lib/supervisor`, `samples`, `systemd`) and keep the five
  whose source survives (`plan-authoring.md`, `lib/metrics`, `lib/pricing`,
  `lib/models`, `docs`). Leave `OPSX_RETIRED_GLOBAL` / `OPSX_RETIRED_PROJECT`
  unchanged, so removal and verification still visit every retired path — including
  `.local/lib/opsx-controller/systemd`, whose three source templates task 3.1
  deletes. Add no third tier, no per-path content check, and no unconditional
  removal line for an installed path whose source is gone.
  - Observable result: the helper parses; no mapping resolves a retired installed
    path to a deleted source; a stale source-absent copy is reported and kept, and
    `--verify` reports it while still exiting zero once the retained pair is
    present.
  - Verify: `bash -n lib/install-common.sh` exits 0; `grep -c -E 'orchestrator/opsx-plan|scripts/opsx-watch-plan|adapters/opencode/bin|adapters/dsh/bin|"lib/orchestrator"|"lib/supervisor"|orchestrator/samples|"systemd"' lib/install-common.sh`
    prints `0`; and this block prints `kept` and exits 0:

    ```
    home=$(mktemp -d)
    env HOME="$home" OPSX_CONTROLLER_MODEL=p/c OPSX_IMPLEMENTER_MODEL=p/i \
      OPSX_REVIEWER_MODEL=p/r OPSX_ARCHIVER_MODEL=p/a \
      bash install.sh --global --only opencode >/dev/null
    mkdir -p "$home/.local/bin" && printf '#!/bin/sh\n' > "$home/.local/bin/opsx-plan"
    env HOME="$home" OPSX_CONTROLLER_MODEL=p/c OPSX_IMPLEMENTER_MODEL=p/i \
      OPSX_REVIEWER_MODEL=p/r OPSX_ARCHIVER_MODEL=p/a \
      bash install.sh --global --only opencode >/dev/null
    test -f "$home/.local/bin/opsx-plan"
    env HOME="$home" OPSX_CONTROLLER_MODEL=p/c OPSX_IMPLEMENTER_MODEL=p/i \
      OPSX_REVIEWER_MODEL=p/r OPSX_ARCHIVER_MODEL=p/a \
      bash install.sh --global --only opencode --verify | tee /dev/stderr | grep -q 'unattributable, kept'
    test -f "$home/.local/bin/opsx-plan" && echo kept
    ```

## 2. Delete the deterministic runtime entrypoint and package

- [x] 2.1 Delete `orchestrator/opsx-plan.py`, the whole `lib/orchestrator` package
  (all 28 modules named in the plan), `scripts/install-orchestrator.sh`, and
  `scripts/opsx-watch-plan`. Remove the now-empty `orchestrator/` directory's
  remaining files in task 8.
  - Observable result: no deterministic entrypoint, runtime module, autopilot
    installer, or watcher source exists, and no remaining code imports one.
  - Verify: `test ! -e orchestrator/opsx-plan.py && test ! -d lib/orchestrator && test ! -e scripts/install-orchestrator.sh && test ! -e scripts/opsx-watch-plan`
    exits 0; `grep -rln 'lib\.orchestrator\|lib/orchestrator' lib scripts adapters install.sh plugins`
    prints nothing (exit 1).

## 3. Delete the supervisor package and its runtime surfaces

- [x] 3.1 Delete `lib/supervisor` in full, the whole `systemd/` source tree
  (`opsx-supervise.service.in`, `opsx-autopilot.service.in`, and
  `opsx-autopilot.service.d/plan.conf.in` — design D1 and the plan-scope
  inference in D2), `adapters/opencode/bin/opsx-supervise`,
  `adapters/opencode/bin/opsx-worker-exec`, and the four supervised OpenCode
  agents (`opsx-supervisor`, `opsx-acceptance-reviewer`, `opsx-fixer`,
  `opsx-verifier`). The autopilot unit is deleted with the `opsx-plan autopilot`
  command it invokes, not left as unreferenced data; no repository file names a
  supervision or autopilot service unit afterwards.
  - Observable result: no supervision module, no service or autopilot unit, no
    shim, and no supervised agent exists; `systemd/` holds no tracked file, and no
    remaining code imports the package or renders a unit template.
  - Verify: `test ! -d lib/supervisor && test ! -e systemd && test ! -e adapters/opencode/bin/opsx-supervise && test ! -e adapters/opencode/bin/opsx-worker-exec`
    exits 0; `ls adapters/opencode/agents`
    lists no `opsx-supervisor.md`, `opsx-acceptance-reviewer.md`, `opsx-fixer.md`,
    or `opsx-verifier.md`;
    `grep -rln 'lib\.supervisor\|lib/supervisor' lib scripts adapters install.sh plugins`
    prints nothing.

## 4. Delete the observation surfaces

- [x] 4.1 Delete `adapters/opencode/commands/opsx-status.md`, the usage-emitter
  plugin (`adapters/opencode/plugins/opsx-usage-emitter.js` and
  `adapters/opencode/plugins/package.json`), and
  `tests/opencode/test-opsx-usage-emitter.js`. Drop the JS suite step from
  `.github/workflows/test.yml`, and remove the plugin and command from any
  installer's inventory and from `adapters/opencode/`'s plugin directory if it is
  left empty.
  - Observable result: the status command, the usage emitter, and its test are
    gone, and no workflow step or installer names them.
  - Verify: `test ! -e adapters/opencode/commands/opsx-status.md && test ! -e adapters/opencode/plugins/opsx-usage-emitter.js && test ! -e tests/opencode/test-opsx-usage-emitter.js`
    exits 0; `grep -nE 'node |npm |opsx-usage-emitter|tests/opencode' .github/workflows/*.yml`
    prints nothing. The installer may retain removal logic for previously deployed copies.

## 5. Delete the retired skills and the DSH dispatch shim

- [x] 5.1 Delete `skills/opsx-plan-manifest`, `skills/opsx-plan-ops`,
  `skills/opsx-supervision`, the `adapters/dsh/bin/opsx-dsh-worker` shim, the
  three `adapters/dsh/agents/opsx-*.md` role files and their
  `adapters/dsh/agent-templates/*.tmpl`, keeping `adapters/dsh/support/`.
  - Observable result: the three skills and the whole DSH execution surface are
    gone; the dsh adapter keeps only its authoring support files.
  - Verify: `test ! -d skills/opsx-plan-manifest && test ! -d skills/opsx-plan-ops && test ! -d skills/opsx-supervision && test ! -e adapters/dsh/bin/opsx-dsh-worker && test ! -d adapters/dsh/agents && test ! -d adapters/dsh/agent-templates`
    exits 0; `ls adapters/dsh` lists only `install.sh`, `support`, and `templates`.

## 6. Delete the controller-round distribution and regenerate

- [x] 6.1 Delete `core/phase-agents/reviewer.md`; the `opsx-reviewer` template and
  generated copy in every distribution; the Claude Code, Codex CLI, plugin, and
  DSH implementer/reviewer/archiver agent copies with their
  `agent-templates/*.tmpl`; and `plugins/opsx-controller/agent-templates/` in
  full. Remove the four non-OpenCode `_SPECS` entries from
  `scripts/generate-phase-agents.py` and drop `reviewer` from the OpenCode role
  tuple, so the declared set is the eight native roles (design D3). Update the
  module docstring's arithmetic, then run
  `python3 scripts/generate-phase-agents.py` and
  `python3 scripts/generate-phase-agents.py --check`.
  - Observable result: eight canonical bodies, eight templates, and eight
    committed outputs; the drift check reports eight and passes; no
    `opsx-reviewer` artifact or generator entry exists anywhere.
  - Verify: `python3 scripts/generate-phase-agents.py --check` prints
    `ok: 8 generated file(s) up to date` and exits 0; `ls core/phase-agents | wc -l`,
    `ls adapters/opencode/agent-templates | wc -l`, and
    `ls adapters/opencode/agents | wc -l` each print `8`;
    `git ls-files | grep -c opsx-reviewer` prints `0`;
    `test ! -d plugins/opsx-controller/agent-templates`.

## 7. Detach the offline utilities from the supervisor ledger

- [x] 7.1 Remove `_ledger_reservation_totals` from `lib/metrics/aggregator.py` and
  stop `collect_core_metrics` from calling it, so the reserved-cost,
  reserved-elapsed, and reservation-count figures are reported as not reported
  rather than `0` (design D4). Import nothing from `lib.supervisor`. Leave
  `lib/pricing/`, `lib/models/`, and every other aggregation function unchanged.
  - Observable result: the aggregation computes every other figure from stored
    records, imports no supervision module, and reports the reserved figures as
    not reported.
  - Verify: `python3 -m unittest tests.lib.metrics.test_aggregator tests.lib.pricing.test_loader`
    passes; `grep -c 'lib\.supervisor\|lib/supervisor\|_ledger_reservation_totals' lib/metrics/aggregator.py`
    prints `0`; `python3 -c 'import lib.metrics.aggregator, lib.pricing'` exits 0
    from the repository root.

## 8. Delete the supervision documentation

- [x] 8.1 Delete `docs/opsx-supervision-runbook.md`,
  `docs/opsx-supervision-service.md`, `docs/opsx-plan-operator-workflow.md`,
  `docs/opsx-autopilot-runbook.md`, `core/plan-supervision.md`,
  `orchestrator/README.md`, `orchestrator/samples/`, the `orchestrator/` directory
  itself, and `core/model-efficiency-workflow.md`, removing their links from
  `core/README.md` and `README.md` (task 12.1 removes the remaining inbound links).
  The two operator documents are deleted rather than corrected: every heading and
  every command in them describes the retired CLI and the deleted autopilot unit,
  so there is no surviving section to rewrite.
  - Observable result: no supervision, autopilot, operator-workflow, or
    deterministic-runtime document remains, and no surviving document links to a
    deleted one.
  - Verify: `test ! -d orchestrator && test ! -e core/plan-supervision.md && test ! -e docs/opsx-supervision-runbook.md && test ! -e docs/opsx-supervision-service.md && test ! -e docs/opsx-plan-operator-workflow.md && test ! -e docs/opsx-autopilot-runbook.md && test ! -e core/model-efficiency-workflow.md`
    exits 0; `grep -rc 'model-efficiency-workflow\|plan-supervision.md\|orchestrator/README' README.md core/README.md docs skills plugins adapters`
    reports `0` for every file it lists.

## 9. Delete the runner-only tests and goldens

- [x] 9.1 Re-home the two `InstalledWorkerExecSurfaceTests` absence assertions from
  `tests/supervisor/test_agent_contracts.py` into
  `tests/installer/test_installers.py` **first**: the surviving installer test must
  assert that `~/.local/bin/opsx-worker-exec` and the `opsx-fixer`,
  `opsx-verifier`, and `opsx-acceptance-reviewer` agents are not installed. Those
  two cases import nothing from `lib.orchestrator` or `lib.supervisor`, and no other
  surviving test asserts the absence, so they are moved rather than deleted. Only
  after that, delete `tests/orchestrator/` in full (`test_module_layout.py`
  included, with `golden/`), `tests/supervisor/` in full,
  `tests/adapters/test_evidence_creep.py`,
  `tests/adapters/test_opsx_dsh_worker.py`,
  `tests/adapters/test_dsh_role_instructions.py`, and the runner goldens under
  `scratchpad/`. Per design D6, `tests/supervisor/test_agent_contracts.py` and
  `tests/supervisor/test_supervision_service.py` are deleted rather than trimmed
  once the re-homed coverage is in place, because every other test in them imports
  a deleted package or runs a deleted installer. Keep
  `tests/adapters/test_retired_ship_surfaces.py` and the native contract suites.
  - Observable result: no test imports a deleted module, the retirement-parity
    absence assertions still run from a retained module, and every remaining suite
    describes a live contract.
  - Verify: `python3 -m unittest tests.installer.test_installers` passes with the
    re-homed class; `test ! -d tests/orchestrator && test ! -d tests/supervisor && test ! -e tests/adapters/test_evidence_creep.py && test ! -e tests/adapters/test_opsx_dsh_worker.py && test ! -e tests/adapters/test_dsh_role_instructions.py`
    exits 0; `grep -c 'opsx-worker-exec\|opsx-acceptance-reviewer' tests/installer/test_installers.py`
    prints a positive count; `grep -rlnE --include='*.py' '^(from|import) (lib\\.)?(orchestrator|supervisor)(\\.|[[:space:]]|$)' tests`
    prints nothing (ignoring bytecode and negative-assertion strings); `python3 -m unittest discover -t . -s tests` passes.

## 10. Retarget the installer attribution tests

- [x] 10.1 Rewrite the attribution cases in `tests/installer/test_installers.py`:
  retarget the tier-1 case onto `core/plan-authoring.md` →
  `~/.local/lib/opsx-controller/plan-authoring.md`, keep the tier-2 marker case and
  the directory cases, drop every case that copies `orchestrator/opsx-plan.py` or
  renders a supervised agent, and add the new source-absent case (a junk
  `~/.local/bin/opsx-plan` and a `lib/supervisor` directory survive the install,
  are reported, are left byte-identical, and `--verify` exits zero). Reverse the
  legacy-upgrade case's systemd expectation: the seeded
  `~/.local/lib/opsx-controller/systemd` tree now has no source, so it is reported
  as `unattributable, kept`, left byte-identical, and `--verify` still exits zero
  (design D1). Receive the assertions re-homed by task 9.1.
  - Observable result: the suite pins the post-change ladder — attributable copies
    are removed, source-absent copies are reported and kept, no case depends on a
    deleted source, and the retired worker/supervised-agent absences are asserted
    from a retained module.
  - Verify: `python3 -m unittest tests.installer.test_installers` passes, and
    `grep -c 'orchestrator/opsx-plan.py\|agents/opsx-supervisor.md' tests/installer/test_installers.py`
    prints `0`.

## 11. Regenerate the generator's test counts

- [x] 11.1 Update `tests/adapters/test_generated_phase_agents.py` so its output
  and template counts derive from the generator's rendered key set (eight, not the
  old `24`/`21`), its role table lists only the eight live roles, and its
  missing-body and empty-body cases use a surviving role instead of
  `core/phase-agents/reviewer.md`.
  - Observable result: the suite asserts the real post-change surface and would
    fail on a stale literal.
  - Verify: `python3 -m unittest tests.adapters.test_generated_phase_agents`
    passes; `grep -c 'reviewer' tests/adapters/test_generated_phase_agents.py`
    prints `0`.

## 12. Correct the live documentation

- [x] 12.1 Rewrite `AGENTS.md` (drop the "deterministic compiled dispatch" model,
  the controller-round sub-agent guidance, and the `orchestrator/` deploy note),
  `README.md`, `CONTRIBUTING.md`, `TODO.md`, `models.example.toml` (every
  `opsx-plan` example, including `models init`, `models show`, `compile`, `run`,
  the `doctor` examples, and the `controller_variant` note),
  `docs/adapters.md`, `docs/claude-code-parity.md`,
  `core/README.md` and the `core/*.md` references, `skills/opsx-controller/` with
  its `references/*`,
  `adapters/codex-cli/plugin/skills/opsx-controller/references/*`, the canonical
  `core/phase-agents/orchestrator.md` and `implementer.md` bodies (regenerated
  OpenCode agents), `core/plan-authoring.md` and its Codex mirror, and the skill
  README/reference bundle plus Codex twin,
  `adapters/*/support/`, the adapter project-guidance snippets,
  and `.serena/memories/`. The two operator documents are deleted (task 8.1), so
  remove every inbound link to them instead of rewriting them: the Documentation
  table's Operator Workflow row in `README.md`, the `TODO.md` ntfy bullet naming
  both documents, and the "See `docs/opsx-plan-operator-workflow.md` for the full
  usage-source precedence chain" sentence in
  `skills/opsx-controller/references/adapters.md` and its
  `adapters/codex-cli/plugin/skills/opsx-controller/references/adapters.md` copy,
  together with the Model Efficiency Workflow links in `README.md`. Each surviving
  document states what is no longer supported, why no compile or supervisor step
  is needed, and that the model-level `opsx-orchestrator` is the single execution
  authority.
  - Observable result: no live document instructs a reader to run a retired
    executable or service, no live document links to a deleted document, and every
    one names the native route.
  - Verify: `grep -rn 'opsx-plan-operator-workflow\|opsx-autopilot-runbook\|model-efficiency-workflow' README.md CONTRIBUTING.md TODO.md AGENTS.md docs core skills plugins adapters .serena`
    prints nothing; `grep -rnE '(^|[^.[:alnum:]_-])opsx-run([^[:alnum:]_-]|$)|opsx-plan compile|opsx-plan run|opsx-watch-plan|opsx-supervise|opsx-worker-exec|opsx-dsh-worker|install-orchestrator' AGENTS.md README.md CONTRIBUTING.md TODO.md models.example.toml docs core skills plugins adapters .serena`
    prints no instruction to run one — every remaining match is a statement that it
    is retired or unsupported, which the task checks by reading each match and
    confirming the surrounding sentence names the retirement.

## 13. Gates

- [x] 13.1 Run the gate in its two honest halves — the pre-archive delta proof and
  the post-archive live-corpus greps — plus the suite, the validators, and the
  worktree check.

  **(a) Pre-archive: delta-scoped.** The retired vocabulary legitimately still
  lives in `openspec/specs/` until the archive commit applies this change's
  deltas: this repository writes `openspec/specs/` only at archive, and the
  worktree carries zero `openspec/specs/` mutation. The pre-archive property is
  therefore not "the live corpus is clean" but "this change's own deltas remove
  every requirement that carries the vocabulary and contribute no new
  occurrence." Prove it with two checks and classify every hit rather than
  counting matches:

  1. `grep -rn 'max_rounds\|no_progress_streak\|implement_invoke\|review_invoke\|archive_invoke\|opsx-dsh-worker' openspec/changes/retire-legacy-execution-and-supervision-runtime/specs/ | grep -v '__pycache__'`
     prints nothing — so no occurrence sits inside an `ADDED` or `MODIFIED`
     requirement body, which is the only place the archive would write one into
     `openspec/specs/`. If it prints a hit, classify it: an occurrence inside a
     `REMOVED` requirement's `**Reason**`/`**Migration**` prose is acceptable
     because the delta deletes that requirement, while an occurrence inside an
     `ADDED` or `MODIFIED` body is a failure to fix in the delta before archive.
  2. The carrier-coverage check prints `REMOVED` or `MODIFIED` for every live
     requirement that carries one of those tokens, and prints neither `UNNAMED`
     (no delta header of that name in the same capability) nor `NOSECTION` (a
     header outside every requirement section):

     ```
     grep -nE '\b(max_rounds|no_progress_streak|implement_invoke|review_invoke|archive_invoke|opsx-dsh-worker)\b' openspec/specs/*/spec.md \
     | while IFS=: read -r f n rest; do
         c=${f#openspec/specs/}; c=${c%/spec.md}
         h=$(awk -v n="$n" 'NR<=n && /^### Requirement:/{x=$0} END{print x}' "$f")
         d="openspec/changes/retire-legacy-execution-and-supervision-runtime/specs/$c/spec.md"
         s=$(awk -v want="$h" '
           /^## / { sec = $0; next }
           $0 == want { print (sec ~ /REMOVED/) ? "REMOVED" : (sec ~ /MODIFIED/) ? "MODIFIED" : (sec ~ /ADDED/) ? "ADDED" : "NOSECTION"; exit }
         ' "$d")
         printf '%-11s %s | %s\n' "${s:-UNNAMED}" "$c" "${h#\#\#\# Requirement: }"
       done | sort -u
     ```

     `REMOVED` means the same capability's delta deletes that requirement;
     `MODIFIED` is acceptable only because check 1 proved the rewritten body
     names none of the tokens, so the archived corpus receives a clean body;
     `ADDED` is a failure (it would insert the vocabulary); `UNNAMED` and
     `NOSECTION` are failures because the requirement would survive verbatim,
     vocabulary included. Recorded for this tree: check 1 prints 0 hits, and
     check 2 classifies 15 carrier requirements — 14 `REMOVED` plus one
     `MODIFIED`, `dsh-adapter | The dsh installer deploys authoring guidance
     only`, whose rewritten body says "a worker shim" descriptively and never
     names `opsx-dsh-worker`.

  **(b) Post-archive: live corpus.** These greps are kept unchanged, and they are
  expected to hold only *after* the archive commit applies the deltas — that is
  the moment they become true, and the orchestrator's handoff verification re-runs
  them there, not this change's implementer. A pre-archive `openspec/specs/` that
  still carries the vocabulary is the expected state of an unarchived change, not
  a defect:
  - `grep -rnE --include='*.md' '\bmax_rounds\b|\bno_progress_streak\b|\bimplement_invoke\b|\breview_invoke\b|\barchive_invoke\b|\bopsx-dsh-worker\b' openspec/specs/`
    returns no match after archive (markdown only, so stale ignored bytecode
    cannot over-match; the word boundaries keep retained field names such as
    `max_rounds_exceeded` and `no_progress` out of it).
  - `grep -rnE --include='*.md' '\bopsx-run\b|\bopsx-plan\b' openspec/specs/`
    may still match after archive, and only the authoring surface name is
    legitimate: the `/opsx-plan` command, the `opsx-plan` skill, and its
    `plan-authoring.md` reference. Every surviving match is read and recorded as
    that surface; any match that mandates a retired executable is a failure.

  **(c) Suite, validators, and worktree composition.** `python3 -m unittest
  discover -t . -s tests` exits 0; `openspec validate
  retire-legacy-execution-and-supervision-runtime --strict` exits 0; `openspec
  validate --all --strict` exits 0. The deleted surfaces are checked by path
  existence rather than by index, so the result does not depend on what is
  staged: `test ! -e systemd && test ! -d lib/orchestrator && test ! -d
  lib/supervisor && test ! -e orchestrator && test ! -e
  scripts/opsx-watch-plan && test ! -e scripts/install-orchestrator.sh && test ! -e
  adapters/opencode/bin/opsx-supervise && test ! -e
  adapters/opencode/bin/opsx-worker-exec && test ! -e
  adapters/dsh/bin/opsx-dsh-worker && test ! -d skills/opsx-plan-manifest &&
  test ! -d skills/opsx-supervision` exits 0, and `git status --porcelain -uall`
  lists only this change's intended paths.
  - Observable result: before archive, this change's deltas are proved to remove
    every live requirement that carries the retired vocabulary and to add none;
    after archive, the live spec corpus carries no retired token and no
    requirement that mandates a retired executable; the retained contract suites
    pass, the validators agree, and the worktree holds only intended edits.

## 14. Carry-forward record

- [x] 14.1 Record, in this change's own artifacts, the two archived-change
  defects this change declines to repair (design D7): the inherited content-blind
  exact-path cleanup from `retire-opsx-ship-conductor` (archived at `1206d20`) and
  `remove-legacy-command-surfaces`, and the `lib/models` `__pycache__` attribution
  gap from `replace-legacy-installation-with-native-inventory` (archived at
  `a95e68d`). Neither becomes a task, a requirement, or an accepted deferral, and
  neither authorizes editing an archived delta or an archived pinned test.
  - Observable result: the artifacts name both origins, the locus, the observed
    and required behavior, the impact, and the disposition, and this change's task
    list contains no repair task for either.
   - Verify: `grep -c 'carry-forward' openspec/changes/retire-legacy-execution-and-supervision-runtime/design.md`
     prints a positive count; `grep -c 'retire-opsx-ship-conductor\|replace-legacy-installation-with-native-inventory' openspec/changes/retire-legacy-execution-and-supervision-runtime/design.md`
     prints a positive count; `grep -c 'rm -f "\$dest_dir/opsx-ship.md"' openspec/changes/retire-legacy-execution-and-supervision-runtime/specs/shared-orchestrator-installation/spec.md`
     prints `1`, proving the inherited lines are copied verbatim rather than altered.

   **Plan-handoff-gate amendment:** the `opsx-ship` occurrence count in
   `openspec/specs/plan-handoff-gate/spec.md` moves from 3 to 2 because this
   change's delta removes the scenario clause “routes no work to `/opsx-ship` or
   `/opsx-plan`”. The pinned guard in
   `tests/adapters/test_retired_ship_surfaces.py` was superseded accordingly;
   authority is the frozen test docstring's delegation that this capability is
   “change 7's to narrow,” and this is change 7.
