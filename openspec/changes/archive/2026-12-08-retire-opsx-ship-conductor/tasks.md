# Tasks: retire-opsx-ship-conductor

Every task is complete only when the named command runs and produces the stated
result. All 29 tasks below are complete and checked, each against a command that
was actually run; a future implementer still marks a box only against a command
it ran itself, never against the checkmark above it.

Ordering rule (intent, not Git ceremony): the generator edit (1.1) lands before
the canonical body and templates are deleted (2.1), because the unmodified
generator raises `GenerateError` (`error: missing canonical body: <path>`, exit
1) once `core/commands/opsx-ship.md` is gone. Within that order, `--check` reports
`ok: 18 generated file(s) up to date` from the moment 1.1 lands, because
`check_outputs()` only inspects the rendered set — it would report the same
thing with every ship output still on disk. That is why the deletions in section
2 are explicit tasks with their own assertions and why section 7.1 adds a parity
test; no drift check will ever report a ship file as stale.

`git rm` is not used: the implementer removes the files and the single archive
commit records the deletions. The Codex bundle copies under
`adapters/codex-cli/plugin/` are never hand-edited — 3.2 regenerates them.

Every absence assertion below reads the WORKTREE (`test ! -e`, `ls`,
`git grep`, `git status`), never `git ls-files`. `git ls-files` reports the
index, so it keeps listing a path whose worktree file has been removed and can
never prove a deletion; a parity mention grep must be scoped to the live trees,
with `openspec/changes/archive/`, `openspec/plans/`, and `docs/handoffs/` never
named in its pathspec. A dirty worktree is the expected state of this change
before its archive commit — the deletions and the regenerated bundle copies are
tracked changes — so content parity, not a clean `git status`, is the evidence.

## 1. Generator and its count test

- [x] 1.1 Reduce `scripts/generate-phase-agents.py` to its one remaining
  canonical source family. Delete `COMMAND_BODY` (line 38), `_COMMAND_SPECS`
  (lines 80-101) together with its comment block (lines 75-79), and the
  command-surface loop in `render_outputs` (lines 169-171). Rewrite the module
  docstring (lines 2-25) from "Two canonical source families" to the single
  family it keeps — one authored body under `core/phase-agents/`, one thin
  `agent-templates/` wrapper per distribution, one `{{phase_body}}` placeholder
  — and drop the "renders both families" sentence. Leave `PHASES`, `PLACEHOLDER`,
  `_SPECS`, `_read_text`, `_read_canonical`, `_note`, `_render`, `_insert_header`,
  `write_outputs`, `check_outputs`, and `main` unchanged. Verify:
  `grep -n 'COMMAND_BODY\|_COMMAND_SPECS\|command-templates\|core/commands'
  scripts/generate-phase-agents.py` prints nothing, and
  `python3 scripts/generate-phase-agents.py --check` prints exactly
  `ok: 18 generated file(s) up to date` and exits 0.

- [x] 1.2 Update `tests/adapters/test_generated_phase_agents.py` to the reduced
  output set: delete `_COMMAND_TEMPLATE_DIRS` (lines 34-39), set
  `_GENERATED_OUTPUT_COUNT = 18`, rewrite the comment above it (lines 41-42) to
  describe six distributions times three phases with no command surfaces, change
  the assertion message (lines 65-70) to read "18 generated outputs (18 phase
  agents)", remove the `shutil.copytree(_ROOT / "core" / "commands", ...)` line
  (107), and drop `_COMMAND_TEMPLATE_DIRS` from the loop iterable (108). Do not
  touch the `_TEMPLATE_DIRS` template-count assertion: it counts
  `agent-templates/` files, which do not change. Verify:
  `python3 -m unittest tests.adapters.test_generated_phase_agents -v` exits 0,
  the run names `test_every_committed_output_matches_rendered_bytes`, and
  `grep -n 'command-templates\|core.*commands' tests/adapters/test_generated_phase_agents.py`
  prints nothing.

- [x] 1.3 Add the retained generator's three fail-closed paths to
  `tests/adapters/test_generated_phase_agents.py` in a new
  `GenerationErrorTests` class. Each test builds a throwaway root under
  `tempfile.TemporaryDirectory()` holding `core/phase-agents/` plus the five
  `agent-templates/` directories (post-1.1 that is the generator's whole input),
  breaks exactly one input, and asserts the in-process `GenerateError` message
  and the `main(["--root", …, "--output-root", …])` exit code with the message
  captured from stderr:
  (a) `test_missing_canonical_body_fails_closed` — remove
  `core/phase-agents/reviewer.md`; expect `missing canonical body:
  <root>/core/phase-agents/reviewer.md`, printed as `error: missing canonical
  body: <root>/core/phase-agents/reviewer.md`, exit `1`;
  (b) `test_missing_template_fails_closed` — remove
  `adapters/dsh/agent-templates/opsx-archiver.md.tmpl`; expect `missing
  template: <root>/adapters/dsh/agent-templates/opsx-archiver.md.tmpl`, printed
  as `error: missing template: …`, exit `1`;
  (c) `test_placeholder_count_mismatch_fails_closed` — rewrite
  `adapters/dsh/agent-templates/opsx-implementer.md.tmpl` with zero and then two
  `{{phase_body}}` placeholders; expect `<template> must contain exactly one
  {{phase_body}} placeholder, found 0` and `… found 2`, each printed as
  `error: <template> must contain exactly one {{phase_body}} placeholder, found
  <n>`, exit `1` both times.
  The module covers committed-output parity, drift, and template shape only
  today; these are the error cases the design's taxonomy claims are preserved.
  Verify: `python3 -m unittest tests.adapters.test_generated_phase_agents -v`
  exits 0 and the run names
  `test_missing_canonical_body_fails_closed`,
  `test_missing_template_fails_closed`, and
  `test_placeholder_count_mismatch_fails_closed`.

## 2. Delete the ship surfaces

- [x] 2.1 Delete the canonical command body and the four command templates, then
  remove the five directories that held only them:
  `core/commands/opsx-ship.md`,
  `adapters/opencode/command-templates/opsx-ship.md.tmpl`,
  `adapters/claude-code/command-templates/opsx-ship.md.tmpl`,
  `adapters/codex-cli/command-templates/opsx-ship.md.tmpl`,
  `plugins/opsx-controller/command-templates/opsx-ship.md.tmpl`, and the now
  empty `core/commands/`, `adapters/opencode/command-templates/`,
  `adapters/claude-code/command-templates/`,
  `adapters/codex-cli/command-templates/`,
  `plugins/opsx-controller/command-templates/` directories. Verify:
  `test ! -e core/commands && test ! -e adapters/opencode/command-templates &&
  test ! -e adapters/claude-code/command-templates &&
  test ! -e adapters/codex-cli/command-templates &&
  test ! -e plugins/opsx-controller/command-templates` succeeds, and the five
  files are absent from the worktree:
  `for p in core/commands/opsx-ship.md
  adapters/opencode/command-templates/opsx-ship.md.tmpl
  adapters/claude-code/command-templates/opsx-ship.md.tmpl
  adapters/codex-cli/command-templates/opsx-ship.md.tmpl
  plugins/opsx-controller/command-templates/opsx-ship.md.tmpl; do
  test ! -e "$p" || echo "PRESENT $p"; done` prints nothing. (`git ls-files`
  is not used here or anywhere below: it reports the index, which still lists
  these paths until the archive commit.)

- [x] 2.2 Delete the four generated command and skill surfaces and the Codex
  plugin bundle copy: `adapters/opencode/commands/opsx-ship.md`,
  `adapters/claude-code/skills/opsx-ship/`,
  `adapters/codex-cli/skills/opsx-ship/`,
  `plugins/opsx-controller/skills/opsx-ship/`, and
  `adapters/codex-cli/plugin/skills/opsx-ship/`. Verify per-path worktree
  absence — not an index listing: `for p in
  adapters/opencode/commands/opsx-ship.md
  adapters/claude-code/skills/opsx-ship adapters/codex-cli/skills/opsx-ship
  plugins/opsx-controller/skills/opsx-ship
  adapters/codex-cli/plugin/skills/opsx-ship; do test ! -e "$p" || echo
  "PRESENT $p"; done` prints nothing. A path-scoped
  `git ls-files '*opsx-ship*'` is the wrong instrument here: it still lists
  these five paths (the index is untouched until the archive commit) and it also
  lists the 8 preserved `openspec/changes/archive/*opsx-ship*` records, so it can
  never print nothing. The full 13-path retirement set is asserted as one set in
  2.5.

- [x] 2.3 Delete the hand-authored OpenCode conductor agent
  `adapters/opencode/agents/opsx-ship.md` (337 lines; it was never generated, so
  regeneration cannot remove it). Verify: `test ! -e
  adapters/opencode/agents/opsx-ship.md` succeeds and
  `grep -rn 'opsx-ship' adapters/opencode/agents/` prints nothing.

- [x] 2.4 Delete the two ship test modules
  `tests/adapters/test_ship_command_surfaces.py` (21 tests) and
  `tests/adapters/test_ship_conductor_contract.py` (10 tests). Verify:
  `ls tests/adapters/test_ship_*.py 2>&1 | grep -c 'No such file'` prints `1`,
  and `python3 -m unittest discover -t . -s tests -v 2>&1 | grep -c test_ship`
  prints `0`.

- [x] 2.5 Prove the retirement set is exactly the 13 deleted live paths — the
  eleven ship assets from 2.1-2.3 plus these two test modules; the retired
  capability spec is amended, not deleted. Verify per-path worktree absence:
  `for p in core/commands/opsx-ship.md
  adapters/opencode/command-templates/opsx-ship.md.tmpl
  adapters/claude-code/command-templates/opsx-ship.md.tmpl
  adapters/codex-cli/command-templates/opsx-ship.md.tmpl
  plugins/opsx-controller/command-templates/opsx-ship.md.tmpl
  adapters/opencode/commands/opsx-ship.md adapters/claude-code/skills/opsx-ship
  adapters/codex-cli/skills/opsx-ship plugins/opsx-controller/skills/opsx-ship
  adapters/codex-cli/plugin/skills/opsx-ship adapters/opencode/agents/opsx-ship.md
  tests/adapters/test_ship_command_surfaces.py
  tests/adapters/test_ship_conductor_contract.py; do test ! -e "$p" || echo
  "PRESENT $p"; done` prints nothing, and nothing outside the set was deleted:
  `git status --porcelain --untracked-files=all | grep -E '^ ?[DA]D|^ ?D' |
  wc -l` prints `13`, and
  `git status --porcelain --untracked-files=all | grep -E '^ ?[DA]D|^ ?D' |
  grep -vi 'ship'` prints nothing. (Those two assertions replace a
  deleted-path-set diff precisely because `git status` reports a deleted
  directory through its tracked leaf files —
  `adapters/claude-code/skills/opsx-ship/SKILL.md`, never
  `adapters/claude-code/skills/opsx-ship` — so its output cannot be compared
  with a list of directory paths. The regex matches the unstaged form ` D` and
  the staged forms `D `, `DD`, and `AD`, so it holds whether or not the
  deletions have been staged; a missed deletion leaves the count at `12`, and a
  deletion outside the set prints a line the `grep -vi 'ship'` filter keeps.)
  Both assertions read the worktree deletion set from `git status`; neither
  uses `git ls-files`, which reports the index and still contains all thirteen
  paths.

## 3. Regeneration and drift

- [x] 3.1 Regenerate the reduced output set: `python3
  scripts/generate-phase-agents.py` prints exactly eighteen `wrote <path>` lines
  and no `opsx-ship` path, and `python3 scripts/generate-phase-agents.py --check`
  then prints `ok: 18 generated file(s) up to date` and exits 0. Verify: the two
  commands above, plus `git status --porcelain` showing no modification to any
  of the eighteen rendered paths and no re-created ship path (the only `D`
  entries are the section 2 deletions).

- [x] 3.2 Regenerate the Codex plugin bundle from the adapter sources:
  `bash adapters/codex-cli/install.sh --plugin`. A dirty
  `git status --porcelain adapters/codex-cli/plugin` is EXPECTED at this point
  and is not evidence of drift: the regeneration writes the retired ship
  skill's deletion and the regenerated copies of the three edited sources into
  tracked bundle files before the archive commit, so the bundle tree cannot be
  clean before that commit. Verify content parity instead of cleanliness.
  `install_plugin` rebuilds `plugin/skills/` as a flattened union — it copies
  `adapters/codex-cli/skills/*` and then `skills/*` into one flat directory — so
  the tree is compared with that union, not with either source alone:
  `tmp=$(mktemp -d) && cp -R adapters/codex-cli/skills/. "$tmp"/ && cp -R
  skills/. "$tmp"/ && diff -r "$tmp" adapters/codex-cli/plugin/skills; rc=$?;
  rm -rf "$tmp"; test "$rc" -eq 0` prints nothing and exits 0 — byte parity for
  every bundled skill, which closes the name-only gap on `opsx-plan`,
  `opsx-plan-manifest`, `opsx-plan-ops`, and `opsx-supervision`, and an entry
  present on only one side prints as `Only in …`. Also
  `cmp adapters/codex-cli/plugin/opsx-controller/plan-authoring.md
  core/plan-authoring.md` exits 0;
  `for f in adapters/codex-cli/agents/*.toml; do cmp "$f"
  "adapters/codex-cli/plugin/agents/$(basename "$f")" || echo "DIFF $f"; done`
  prints nothing; and `test ! -e adapters/codex-cli/plugin/skills/opsx-ship`
  succeeds. Copied skills, copied TOML agents, and the copied plan-authoring
  reference are therefore all proved byte-for-byte; the one bundle file these
  checks do not cover, `.codex-plugin/plugin.json`, is hand-authored and edited
  by no task. Every `git status` entry under `plugin/` must therefore mirror a
  source-side change, and no bundle-only file survives.

  Note on ordering: `tests/installer/test_installers.py::test_codex_plugin_bundle_includes_ship_skill`
  asserts the bundle ship skill exists, so it goes red between this task and
  4.4, which deletes it. That intra-round window is expected; 4.4 and 7.2 prove
  the final state.

## 4. Installers and installer tests

- [x] 4.1 OpenCode stale-asset cleanup in `adapters/opencode/install.sh`: add
  `opsx-ship.md` to the stale-command list in `install_commands` (the
  `for legacy in opsx-author.md … opsx-drive.md` loop at line 58), and add
  `rm -f "$dest_dir/opsx-ship.md"` in `install_agents` beside the existing
  `rm -f "$dest_dir/opsx-controller.md"` (line 75). Verify:
  `grep -n 'opsx-ship' adapters/opencode/install.sh` shows exactly those two
  removal sites and no install of a ship file, and
  `bash -n adapters/opencode/install.sh` exits 0.

- [x] 4.2 Claude Code stale-asset cleanup in `adapters/claude-code/install.sh`:
  add `rm -rf "$dest_root/opsx-ship"` in `install_skills` beside
  `rm -rf "$dest_root/opsx-drive"` (line 46). Verify:
  `grep -n 'opsx-ship' adapters/claude-code/install.sh` shows exactly that one
  removal line and no install of a ship skill, and
  `bash -n adapters/claude-code/install.sh` exits 0.

- [x] 4.3 Codex CLI stale-asset cleanup in `adapters/codex-cli/install.sh`: add
  `rm -rf "$dest_root/opsx-ship"` in `install_skills` beside the
  `opsx-drive` removal (line 41), and `rm -rf "$plugin_dir/skills/opsx-ship"` in
  `install_plugin` beside `rm -rf "$plugin_dir/skills/opsx-drive"` (line 184).
  Verify: `grep -n 'opsx-ship' adapters/codex-cli/install.sh` shows exactly those
  two removal lines and no install of a ship skill, and
  `bash -n adapters/codex-cli/install.sh` exits 0.

- [x] 4.4 Update `tests/installer/test_installers.py`: delete
  `test_opencode_global_installs_ship_command_and_agent`,
  `test_claude_global_installs_ship_skill`,
  `test_codex_global_installs_ship_skill`, and
  `test_codex_plugin_bundle_includes_ship_skill`. Keep
  `test_opencode_global_installs_handoff_gate_agents` (it asserts the auditor and
  hygiene agents, not ship) and keep its class, renamed to
  `HandoffGateAgentInstallerTests` with a docstring that names the phase
  transition gate agents instead of the `/opsx-ship` surface. Verify:
  `python3 -m unittest tests.installer.test_installers -v` exits 0, the run names
  `test_opencode_global_installs_handoff_gate_agents`, and
  `grep -n 'ShipSurface' tests/installer/test_installers.py` prints nothing.
  **Amended post-implementation.** The original form instead required
  `grep -n 'opsx-ship\|ShipSurface' tests/installer/test_installers.py` to print
  nothing; that was unsatisfiable given tasks 4.5 and 4.6, which require this
  same file to seed `opsx-ship` paths and to prove stale-asset removal, so the
  retired asset is named there legitimately. The true implemented state this
  task is accepted against: `ShipSurface` appears nowhere in the file; the class
  is `HandoffGateAgentInstallerTests`; and
  `test_opencode_global_installs_handoff_gate_agents` still exists. Every
  remaining `opsx-ship` mention in the file is a removal-or-absence assertion
  inside `HandoffGateAgentInstallerTests` — either the seeded stale path, the
  assertion that the seeded path is gone, or a failure message naming it — across
  the tasks 4.5/4.6 stale-removal tests
  (`test_opencode_reinstall_removes_stale_ship_command_and_agent`,
  `test_claude_reinstall_removes_stale_ship_skill`,
  `test_codex_reinstall_removes_stale_ship_skill`, and
  `test_codex_plugin_regeneration_removes_stale_ship_skill`), the task 4.7
  project-mode stale-removal tests, and
  `test_opencode_global_installs_no_ship_artifact`, a negative assertion that a
  global install deploys no ship command or agent. This clause records no count
  on purpose: tests are still being added to this file, so a fixed number here
  goes stale and re-introduces exactly the contradiction this amendment removes.
  The durable claim to re-check is the one above — no mention names a live route
  and none installs anything.

- [x] 4.5 Add the reinstall-removes-a-ship-artifact tests to
  `tests/installer/test_installers.py`, each in a temporary `HOME` seeded with a
  fake previously installed ship artifact before the installer runs:
  OpenCode (`<home>/.config/opencode/commands/opsx-ship.md` and
  `<home>/.config/opencode/agents/opsx-ship.md`), Claude Code
  (`<home>/.claude/skills/opsx-ship/SKILL.md`), and Codex CLI
  (`<home>/.agents/skills/opsx-ship/SKILL.md`). Each test asserts the seeded path
  no longer exists after `_run_installer`, and the OpenCode test additionally
  asserts no `opsx-ship` file remains anywhere under the client config root.
  Verify: `python3 -m unittest tests.installer.test_installers -v` exits 0 and
  the run names the three new tests.

- [x] 4.6 Add the seeded-stale-bundle regression to
  `tests/installer/test_installers.py` as
  `test_codex_plugin_regeneration_removes_stale_ship_skill`: a deliberately
  installed Codex plugin bundle copy must not survive `--plugin` regeneration.
  Build a throwaway tree under `tempfile.TemporaryDirectory()` containing
  copies of `adapters/codex-cli/` (its `install.sh`, `agents/`, `skills/`, and
  `plugin/`), `lib/install-common.sh`, `skills/`, and `core/plan-authoring.md`
  — the paths the script resolves from `SCRIPT_DIR`, its `../../lib` sibling,
  and `ROOT_DIR`; write `<tmp>/adapters/codex-cli/plugin/skills/opsx-ship/SKILL.md`
  to simulate a previously installed bundle; run
  `subprocess.run(["bash", str(tmp_installer), "--plugin"], check=True)`; then
  assert `<tmp>/adapters/codex-cli/plugin/skills/opsx-ship` no longer exists,
  that `<tmp>/adapters/codex-cli/plugin/skills` holds exactly the union of
  `<tmp>/adapters/codex-cli/skills` and `<tmp>/skills`, and that the real
  worktree paths `adapters/codex-cli/plugin/skills/opsx-ship` and its siblings
  were neither created nor modified by the test — the installer is invoked on
  the copy, so `--plugin` never writes the repository's bundle. This is
  meaningful only after 2.2 deleted `adapters/codex-cli/skills/opsx-ship/`:
  while that source still exists the `cp -R` loop re-seeds the seeded copy,
  which is exactly the regression this test pins. Verify:
  `python3 -m unittest tests.installer.test_installers -v` exits 0, the run
  names `test_codex_plugin_regeneration_removes_stale_ship_skill`, and
  `git status --porcelain adapters/codex-cli/plugin` is unchanged by that test
  run.

- [x] 4.7 Add the project-mode counterpart to 4.5: one seeded-stale-removal
  regression per supported adapter under a temporary project directory
  — `test_opencode_project_reinstall_removes_stale_ship_command_and_agent`,
  `test_claude_project_reinstall_removes_stale_ship_skill`, and
  `test_codex_project_reinstall_removes_stale_ship_skill` — each seeded before
  the install and each also asserting a supported project surface survived. The
  spec requires the removal for a run "globally **or into a project**", and
  `install_project` reaches the cleanup through the same helpers as
  `install_global`, so this pins the routing that a global-only cleanup
  regression would break. No Codex project `--plugin` variant: `install_project`
  never calls `install_plugin`, so there is no project-mode bundle to
  regenerate. Verify: `python3 -m unittest tests.installer.test_installers -v`
  exits 0 and names those three tests.

## 5. Documentation routing

- [x] 5.1 `README.md`: delete the `/opsx-ship <change-id>` row of the "Driving a
  single change" table (line 225) and the paragraph that follows it (lines
  229-230), and drop the "`/opsx-ship` is a separate legacy conductor contract…"
  sentence in the standalone-path section (line 306). Leave the `opsx-run`,
  `opsx-plan`, and `opsx-orchestrator` rows and the handoff section intact.
  Verify: `grep -n 'opsx-ship' README.md` prints nothing, and
  `grep -n 'opsx-run <change-id>\|opsx-plan\b\|opsx-orchestrator' README.md`
  still matches.

- [x] 5.2 `AGENTS.md`, `core/plan-authoring.md`, `core/README.md`: drop the
  `/opsx-ship` sentence from the standalone-route paragraph in `AGENTS.md`
  (lines 219-222) and in `core/plan-authoring.md` (line 436), and remove the
  `commands/opsx-ship.md` bullet with its "command-templates" sentence from
  `core/README.md` (lines 23-26). Keep the `opsx-run` and standalone
  `opsx-orchestrator` statements. Verify:
  `grep -n 'opsx-ship' AGENTS.md core/plan-authoring.md core/README.md` prints
  nothing, and `grep -n 'phase-agents/' core/README.md` still matches.

- [x] 5.3 `skills/opsx-controller/SKILL.md` and
  `skills/opsx-controller/references/adapters.md`: remove the interactive
  single-change paragraph (SKILL.md lines 81-89) and the ship scope clause and
  paragraph (references/adapters.md lines 3-4 and 25-33), so both documents route
  per-change work to the upstream OpenSpec commands and skills. Verify:
  `grep -n 'opsx-ship' skills/opsx-controller/SKILL.md
  skills/opsx-controller/references/adapters.md` prints nothing, and
  `grep -n 'upstream OpenSpec' skills/opsx-controller/SKILL.md` still matches.

- [x] 5.4 `adapters/opencode/agents/opsx-orchestrator.md` and
  `docs/adapters.md`: remove both `/opsx-ship` clauses from the orchestrator
  agent (lines 63-66 and 117) so the surviving rule says the two standalone
  forms are not routed to any per-change conductor, and remove from
  `docs/adapters.md` the command-surface generation subsection (lines 101-113),
  the OpenCode ship command and agent bullets (lines 121-123), the Claude ship
  skill bullet (lines 386-390), the Codex ship skill bullet (lines 446-452), and
  the Codex "`/opsx-ship` is unsupported" requirements note (lines 469-477).
  Verify: `grep -n 'opsx-ship' adapters/opencode/agents/opsx-orchestrator.md
  docs/adapters.md` prints nothing; the orchestrator agent still names
  `START_CHANGE`, `opsx-change-writer`, `opsx-implementer`, `opsx-review`, and
  `opsx-archiver`; and `grep -n 'generate-phase-agents.py' docs/adapters.md`
  still matches.

- [x] 5.5 `plugins/opsx-controller/README.md`: remove the
  `/opsx-controller:opsx-ship` invocation line (line 16) and the
  `skills/opsx-ship/SKILL.md` bullet (lines 22-25). Verify:
  `grep -n 'opsx-ship' plugins/opsx-controller/README.md` prints nothing, and
  `grep -n 'opsx-controller:opsx-plan' plugins/opsx-controller/README.md` still
  matches.

## 6. Spec deltas

- [x] 6.1 Prove the retirement delta is complete against the live capability:
  every requirement block in
  `openspec/specs/per-change-conclusion-command/spec.md` is named in the
  delta's `## REMOVED Requirements` block, and the delta's `## ADDED
  Requirements` block holds exactly one supersession requirement. Verify by
  header-set comparison:
  `diff <(sed -n '/^## REMOVED/,/^## ADDED/p'
  openspec/changes/retire-opsx-ship-conductor/specs/per-change-conclusion-command/spec.md
  | grep '^### Requirement:' | sed 's/^### Requirement: //' | sort) <(sed -n
  '/^## Requirements/,$p' openspec/specs/per-change-conclusion-command/spec.md |
  grep '^### Requirement:' | sed 's/^##* Requirement: //' | sort)` prints
  nothing, and `grep -c '^#### Scenario:'` on the added requirement is 3.

- [x] 6.2 Prove the two amended deltas neither drop nor silently restate a live
  requirement. In
  `openspec/changes/retire-opsx-ship-conductor/specs/conductor-delegation-contract/spec.md`
  the `## ADDED Requirements` block names one requirement not already present
  and every live requirement of
  `openspec/specs/conductor-delegation-contract/spec.md` appears there
  unmodified in no delta section. In
  `openspec/changes/retire-opsx-ship-conductor/specs/phase-agent-generation/spec.md`
  the two `## MODIFIED Requirements` headers match live headers exactly and the
  file contains no `## REMOVED Requirements` block. Verify:
  `grep -c '^### Requirement:' openspec/specs/phase-agent-generation/spec.md`
  prints `5`, the delta's modified names are a strict subset of those five, and
  the delta set is exactly the three intended capabilities:
  `ls -1 openspec/changes/retire-opsx-ship-conductor/specs` prints
  `conductor-delegation-contract`, `per-change-conclusion-command`, and
  `phase-agent-generation` in that order, and `test ! -d
  openspec/changes/retire-opsx-ship-conductor/specs/plan-handoff-gate` exits `0`
  with no output. A text grep is not the instrument for that claim: it is a
  permanent false positive here, because the `**Migration**:` prose of the
  removed requirements in `per-change-conclusion-command/spec.md` legitimately
  cites the `plan-handoff-gate` contract and stays after implementation —
  `grep -n 'plan-handoff-gate' -r
  openspec/changes/retire-opsx-ship-conductor/specs` matches line 41 today and
  must still match when this change is done.

- [x] 6.3 Prove the boundary held: no archived record, no plan document, no
  handoff record, and no `plan-handoff-gate` wording was edited. Verify:
  `git status --porcelain openspec/changes/archive openspec/plans docs/handoffs
  openspec/specs/plan-handoff-gate` prints nothing;
  `grep -c 'opsx-ship' openspec/specs/plan-handoff-gate/spec.md` prints `3`;
  and `grep -rl 'opsx-ship' openspec/changes/archive | wc -l` stays at least
  `17`.

## 7. Verification and retirement parity

- [x] 7.1 Add `tests/adapters/test_retired_ship_surfaces.py`, the compensating
  parity guard for the 31 deleted ship tests. Every assertion reads the
  WORKTREE. It asserts: `render_outputs()` returns exactly 18 paths and none
  contains `opsx-ship`; `scripts/generate-phase-agents.py` mentions no
  `COMMAND_BODY`, `_COMMAND_SPECS`, `command-templates`, or `core/commands`; no
  path whose name contains `opsx-ship` exists on disk under `core`,
  `adapters`, `plugins`, `skills`, or `tests` (walk the worktree, e.g.
  `Path.rglob("*opsx-ship*")`, not `git ls-files`, which reports the index and
  still lists all thirteen deleted paths until the archive commit);
  `core/commands/` and the four `command-templates/` directories do not exist;
  each adapter installer contains a removal for its ship asset and no install of
  one; the owned documentation set (`README.md`, `AGENTS.md`, `core/README.md`,
  `core/plan-authoring.md`, `skills/opsx-controller/SKILL.md`,
  `skills/opsx-controller/references/adapters.md`,
  `adapters/opencode/agents/opsx-orchestrator.md`, `docs/adapters.md`,
  `plugins/opsx-controller/README.md`) contains no `/opsx-ship`; and no file
  under the owned roots defines a forwarding wrapper or alias for it.
  The live-route parity assertion is
  `git grep -l 'opsx-ship' -- core adapters plugins skills README.md AGENTS.md
  docs/adapters.md`. **Amended post-implementation.** The original form required
  that command to print nothing and exit `1`; that was unsatisfiable by design,
  because tasks 4.1-4.3 require literal `opsx-ship` removal lines inside
  `adapters/opencode/install.sh`, `adapters/claude-code/install.sh`, and
  `adapters/codex-cli/install.sh`, all inside the `adapters` pathspec. The
  implemented, faithful form is a closed allowlist: the command must match only
  the five installer cleanup lines — `for legacy in …opsx-ship.md…; do` and
  `rm -f "$dest_dir/opsx-ship.md"` in `adapters/opencode/install.sh`,
  `rm -rf "$dest_root/opsx-ship"` in `adapters/claude-code/install.sh` and in
  `adapters/codex-cli/install.sh`, and `rm -rf "$plugin_dir/skills/opsx-ship"`
  in `adapters/codex-cli/install.sh` — each an exact-path removal and never an
  install or a route. That is what the suite asserts:
  `tests/adapters/test_retired_ship_surfaces.py::test_live_route_pathspec_has_no_ship_route`
  pins the matched file set to those three installers and each matching line to
  the allowlist, and `::test_no_installer_installs_a_ship_asset` asserts every
  `opsx-ship` line in an installer is a removal. This follows the project's
  established convention: `adapters/*/install.sh` still carries `opsx-drive`
  removal lines for that fully retired feature, for exactly the same reason.
  That pathspec remains the assertion, and `git grep` (unlike `git ls-files`)
  reads the worktree, so an unstaged deletion is visible to it; the pathspec
  keeps every live route in scope while the surviving matches are proved to be
  cleanups. A broader `-- .` form is not an assertion at all: even with
  `':(exclude)openspec/changes/archive'`, `':(exclude)openspec/plans'`, and
  `':(exclude)docs/handoffs'` it still matches live `openspec/specs/` prose and
  this change's own artifact text by design.
  In the other direction, the ship mentions that must survive are exactly
  `openspec/changes/archive/` (17 files, including
  `2026-10-11-add-opsx-ship-command/` and
  `2026-12-02-fix-opsx-ship-review-shell-and-handoff/`),
  `openspec/plans/agent-first-architecture-overhaul-plan.md`, and
  `docs/handoffs/2026-11-24-admin-panel-orchestrator-thread.md` — so the change
  narrowed live routes only. Verify:
  `python3 -m unittest tests.adapters.test_retired_ship_surfaces -v` exits 0 and
  names the path, route, installer, history-preservation, and no-alias
  assertions.

- [x] 7.2 Run both suites from the repository root:
  `python3 -m unittest discover -t . -s tests` exits 0, and
  `node tests/opencode/test-opsx-usage-emitter.js` exits 0.

- [x] 7.3 Run the OpenSpec gates:
  `openspec validate retire-opsx-ship-conductor --strict` prints
  `Change 'retire-opsx-ship-conductor' is valid` and exits 0, and
  `openspec validate --all --strict` exits 0 with no failed change — including
  the retired `per-change-conclusion-command`, whose only requirement is the
  supersession requirement.

- [x] 7.4 Run the read-only plan validator over the governing plan:
  `python3 scripts/plan_validator.py
  openspec/plans/agent-first-architecture-overhaul-plan.md` prints nothing and
  exits 0, proving this change left the plan document untouched and still
  structurally valid.

## Notes carried out of this change

Installed ship assets on an operator machine disappear only when that adapter is
reinstalled (`bash install.sh --global --verify`), and a running session keeps
its loaded ship definition until it restarts. `docs/handoffs/` records and
archived changes keep their ship mentions by design, and `plan-handoff-gate`
keeps its ship sentences for change 7 to narrow.

## Verify-clause reconciliations (recorded post-implementation)

Two literal `Verify:` clauses in this file were unsatisfiable as originally
written, because each contradicted requirements stated by other tasks in the
same change. Both were implemented as faithful but different assertions, and the
clauses above now state what the code actually proves. Nothing was faked; the
original wording was simply impossible.

- **Task 7.1 — `git grep -l 'opsx-ship' -- core adapters plugins skills
  README.md AGENTS.md docs/adapters.md` must "print nothing and exit 1".**
  Impossible: tasks 4.1-4.3 require literal `opsx-ship` removal lines in the
  three adapter installers, and `adapters/` is inside that pathspec, so a
  correct implementation always matches. Implemented instead: a closed allowlist
  of the five installer cleanup lines, each an exact-path removal and never an
  install or route, pinned by
  `tests/adapters/test_retired_ship_surfaces.py::test_live_route_pathspec_has_no_ship_route`
  and `::test_no_installer_installs_a_ship_asset`. The `opsx-drive` removal
  lines in `adapters/*/install.sh` are the existing precedent for a fully
  retired feature.

- **Task 4.4 — `grep -n 'opsx-ship\|ShipSurface' tests/installer/test_installers.py`
  must print nothing.** Impossible: tasks 4.5 and 4.6 require that same file to
  seed `opsx-ship` paths and to assert stale-asset removal, so the retired asset
  must be named there. Implemented instead: `ShipSurface` appears nowhere, the
  class is `HandoffGateAgentInstallerTests`, and
  `test_opencode_global_installs_handoff_gate_agents` still exists; every
  remaining `opsx-ship` mention in the file is a removal-or-absence assertion
  inside `HandoffGateAgentInstallerTests` (no live route, no install).
