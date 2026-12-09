# Tasks: replace-legacy-installation-with-native-inventory

## 1. Shared installer helper

- [x] 1.1 Rewrite `lib/install-common.sh` around the declared inventory. Delete `install_files`, `install_agents_with_models`, the adapter-shadowed `install_support_readme`, `OPSX_SUPERVISED_AGENT_ROLES`, `opsx_supervised_role_for_agent`, `install_supervised_agents`, `verify_supervised_agents_and_skill`, and `verify_supervision_service_packaging`. Narrow `OPSX_MODEL_ROLES` to `CONTROLLER IMPLEMENTER REVIEWER ARCHIVER` and drop the four supervised `OPSX_VARIANT_DEFAULT_*` values from the install path. Add the retained and retired inventory declarations (exact paths only, no globs) and `opsx_remove_attributed <surface> <root> <suffix>` implementing exactly design D4's two tiers in order — (1) the repository source still exists and a fresh render of it under the current model environment is byte-identical to the installed file, (2) the file carries the phase-agent generator's marker comment — removing an attributed file or directory and printing the path with its verdict otherwise. The attribution render gets its own eight-role substitution table (the four retained roles plus `SUPERVISOR`, `ACCEPTANCE_REVIEWER`, `FIXER`, `VERIFIER` with their historical `high` variant defaults) so a supervised agent installed by a previous version still compares byte-for-byte, since `OPSX_MODEL_ROLES` no longer carries those roles. Carries no per-path table of content checks and no path-only attribution. Also add `install_shared_validator <global|project> <path>` and `verify_shared_validator <scope> <path>`, give `sure_gitignore` its `.opsx-controller/.gitignore` caller (design D6), and make `install_agent` abort when its rendered output still contains `{env:` (design D5).
  - Observable result: the helper parses, names no retired helper, declares the inventory, and exposes the two-tier attribution function, the validator pair installer, and its verifier.
  - Verify: `bash -n lib/install-common.sh` exits 0; each of these prints `0`:
    `grep -c -E 'install_files|install_agents_with_models|verify_supervised_agents_and_skill|opsx_supervised_role_for_agent|install_supervised_agents|verify_supervision_service_packaging|OPSX_SUPERVISED_AGENT_ROLES|opsx_retired_asset_matches|opsx_report_unattributed' lib/install-common.sh`
    `grep -c -E 'OPSX_RETIRED_PATH_ALLOWLIST|frontmatter-description:|literal:|directory:' lib/install-common.sh` (the removed machinery is absent)
    and these print a positive count:
    `grep -c 'OPSX_MODEL_ROLES=(CONTROLLER IMPLEMENTER REVIEWER ARCHIVER)' lib/install-common.sh` (exactly `1`),
    `grep -c 'SUPERVISOR' lib/install-common.sh` (occurrences only in the attribution role table, proving the retired roles survive for attribution and not for install).

## 2. OpenCode adapter

- [x] 2.1 Rewrite `adapters/opencode/install.sh` around the retained inventory: install exactly the eight native agents by name, the `opsx-controller` skill, the `opsx-plan` command, the support README and `plan-authoring.md`, and the validator pair through the shared helper. Remove `install_plugins`, the supervised-agent install path, `install_supervise_shim`, and the `scripts/install-orchestrator.sh` call. **Leave the inherited legacy exact-path lines exactly as they are, unconditional and unchanged:** the `for legacy in opsx-author.md opsx-archive-no-prompt.md opsx-verify-auto.md opsx-review.md opsx-drive.md opsx-ship.md; do` header with its `rm -f "$dest_dir/$legacy"` body, `rm -f "$dest_dir/opsx-controller.md"`, and `rm -f "$dest_dir/opsx-ship.md"`. Do not wrap, gate, or extend them, and do not introduce any new line naming `opsx-ship`: this change neither tightens nor loosens them (design, "The recorded legacy-exact-path exception"), and `tests/adapters/test_retired_ship_surfaces.py::test_no_installer_installs_a_ship_asset` accepts only a comment, the existing `for legacy …; do` header, or an `rm -f` / `rm -rf` line. Remove the remaining retired inventory entries — the retired skills, the usage-emitter plugin and its `package.json`, and the retired agents — through `opsx_remove_attributed`. Add the `opsx-reviewer`, the four supervised agents, the `opsx-status` command, and the three retired skills to the retired inventory, and implement `--dry-run` and verify-only `--verify` for both scopes.
  - Observable result: a global install deploys the eight agents, the validator pair, and no retired executable, plugin, or agent; a preview of a pristine home writes nothing; the ship file the earlier change's test writes is still removed by the unchanged line.
  - Verify: this block, which must be run from the repository root:
    ```
    repo=$PWD
    home=$(mktemp -d)
    env HOME="$home" OPSX_CONTROLLER_MODEL=p/c OPSX_IMPLEMENTER_MODEL=p/i \
      OPSX_REVIEWER_MODEL=p/r OPSX_ARCHIVER_MODEL=p/a \
      bash adapters/opencode/install.sh --global --dry-run
    test "$(find "$home" -mindepth 1 | wc -l)" -eq 0
    env HOME="$home" OPSX_CONTROLLER_MODEL=p/c OPSX_IMPLEMENTER_MODEL=p/i \
      OPSX_REVIEWER_MODEL=p/r OPSX_ARCHIVER_MODEL=p/a \
      bash adapters/opencode/install.sh --global
    test "$(ls "$home/.config/opencode/agents"/*.md | wc -l)" -eq 8
    test -x "$home/.local/bin/opsx-validate"
    test -f "$home/.local/lib/opsx-controller/plan_validator.py"
    test ! -e "$home/.local/bin/opsx-plan"
    test ! -e "$home/.local/bin/opsx-supervise"
    test ! -e "$home/.config/opencode/agents/opsx-reviewer.md"
    test ! -e "$home/.config/opencode/commands/opsx-status.md"
    test ! -d "$home/.config/opencode/skills/opsx-supervision"
    test ! -e "$home/.config/opencode/plugins/opsx-usage-emitter.js"
    ( cd "$home" && "$home/.local/bin/opsx-validate" "$repo/openspec/plans/agent-first-architecture-overhaul-plan.md" )
    env HOME="$home" OPSX_CONTROLLER_MODEL=p/c OPSX_IMPLEMENTER_MODEL=p/i \
      OPSX_REVIEWER_MODEL=p/r OPSX_ARCHIVER_MODEL=p/a \
      bash adapters/opencode/install.sh --global --verify
    ```

## 3. Claude Code adapter

- [x] 3.1 Rewrite `adapters/claude-code/install.sh` to install `opsx-plan-author` as its only agent, the authoring `opsx-plan` skill, the `opsx-controller` skill, the support README, `plan-authoring.md`, and the validator pair; add the three execution agent copies and the `opsx-plan-manifest`, `opsx-plan-ops`, and `opsx-supervision` skills to the retired inventory; add `--dry-run` and verify-only `--verify`. **Leave the inherited `rm -rf "$dest_root/opsx-ship"` and `rm -rf "$dest_root/opsx-drive"` lines verbatim, unconditional, and un-gated** — they are the recorded legacy exception, unchanged by this change. Remove the retired skills and agent copies through `opsx_remove_attributed`. The global install requires all four `OPSX_*_MODEL` values configured: `install_agent` fails closed on unresolved `{env:` placeholders, rather than deploying a broken agent.
  - Observable result: the installed agent directory holds only `opsx-plan-author.md` and the installed skill set is exactly the two retained skills; a stale `opsx-ship` skill directory is still removed by the unchanged line.
  - Verify:
    ```
    home=$(mktemp -d)
     env HOME="$home" OPSX_CONTROLLER_MODEL=p/c OPSX_IMPLEMENTER_MODEL=p/i \
       OPSX_REVIEWER_MODEL=p/r OPSX_ARCHIVER_MODEL=p/a \
       bash adapters/claude-code/install.sh --global
    test "$(ls "$home/.claude/agents")" = "opsx-plan-author.md"
    test "$(ls "$home/.claude/skills" | sort | tr '\n' ' ')" = "opsx-controller opsx-plan "
    test ! -e "$home/.claude/skills/opsx-plan-manifest"
    mkdir -p "$home/.claude/skills/opsx-ship" && printf 'stale\n' > "$home/.claude/skills/opsx-ship/SKILL.md"
     env HOME="$home" OPSX_CONTROLLER_MODEL=p/c OPSX_IMPLEMENTER_MODEL=p/i \
       OPSX_REVIEWER_MODEL=p/r OPSX_ARCHIVER_MODEL=p/a \
       bash adapters/claude-code/install.sh --global
    test ! -e "$home/.claude/skills/opsx-ship"
     env HOME="$home" OPSX_CONTROLLER_MODEL=p/c OPSX_IMPLEMENTER_MODEL=p/i \
       OPSX_REVIEWER_MODEL=p/r OPSX_ARCHIVER_MODEL=p/a \
       bash adapters/claude-code/install.sh --global --verify
    ```

## 4. Codex CLI adapter

- [x] 4.1 Rewrite `adapters/codex-cli/install.sh` to install the `opsx-plan` and `opsx-controller` skills, the support README, `plan-authoring.md`, and the validator pair, and to install no `.toml` execution agent. Narrow `--plugin` so it regenerates the bundle with the manifest, the two authoring skills, and the reference, and writes no agent copy (design D9). Add the three execution agents and the three retired skills to the retired inventory; add `--dry-run` and verify-only `--verify`. **Leave the four inherited lines verbatim, unconditional, and un-gated:** `rm -rf "$dest_root/opsx-ship"`, `rm -rf "$dest_root/opsx-drive"`, `rm -rf "$plugin_dir/skills/opsx-ship"`, and `rm -rf "$plugin_dir/skills/opsx-drive"`. Remove the other retired skills and agent copies through `opsx_remove_attributed`.
  - Observable result: a global install writes no Codex agent, and a regenerated bundle carries the two authoring skills and none of the retired ones; a stale `opsx-ship` skill directory is still removed by the unchanged line.
  - Verify:
    ```
    home=$(mktemp -d)
    env HOME="$home" OPSX_CONTROLLER_MODEL=p/c OPSX_IMPLEMENTER_MODEL=p/i \
      OPSX_REVIEWER_MODEL=p/r OPSX_ARCHIVER_MODEL=p/a \
      bash adapters/codex-cli/install.sh --global
    test ! -e "$home/.codex/agents/opsx-implementer.toml"
    test "$(ls "$home/.agents/skills" | sort | tr '\n' ' ')" = "opsx-controller opsx-plan "
    bash adapters/codex-cli/install.sh --plugin
    test "$(ls adapters/codex-cli/plugin/skills | sort | tr '\n' ' ')" = "opsx-controller opsx-plan "
    env HOME="$home" OPSX_CONTROLLER_MODEL=p/c OPSX_IMPLEMENTER_MODEL=p/i \
      OPSX_REVIEWER_MODEL=p/r OPSX_ARCHIVER_MODEL=p/a \
      bash adapters/codex-cli/install.sh --global --verify
    ```
  - The plugin regeneration deletes `adapters/codex-cli/plugin/skills/{opsx-plan-manifest,opsx-plan-ops,opsx-supervision}` in the worktree. Those deletions are part of this change; leave them staged for the archive commit rather than reverting them.

## 5. dsh adapter

- [x] 5.1 Rewrite `adapters/dsh/install.sh` to be authoring-only: install the support README and `plan-authoring.md` at global and project scope, install no shim, no role file, and no validator pair — drop the `scripts/install-orchestrator.sh` call entirely so the shared validator install never runs from this adapter (design D15), drop the Node type-stripping warning (design D10), and handle a legacy shim and legacy role files through the retired inventory. Add `--dry-run` and verify-only `--verify`.
  - Observable result: the dsh support directory holds exactly the two authoring files, and no worker shim, validator module, or `opsx-validate` entry point exists after a dsh install.
  - Verify:
    ```
    home=$(mktemp -d)
    env HOME="$home" OPSX_CONTROLLER_MODEL=p/c OPSX_IMPLEMENTER_MODEL=p/i \
      OPSX_REVIEWER_MODEL=p/r OPSX_ARCHIVER_MODEL=p/a \
      bash adapters/dsh/install.sh --global
    test "$(ls "$home/.config/opsx-controller/dsh" | sort | tr '\n' ' ')" = "README.md plan-authoring.md "
    test ! -e "$home/.local/bin/opsx-dsh-worker"
    test ! -e "$home/.local/bin/opsx-validate"
    test ! -e "$home/.local/lib/opsx-controller/plan_validator.py"
    env HOME="$home" OPSX_CONTROLLER_MODEL=p/c OPSX_IMPLEMENTER_MODEL=p/i \
      OPSX_REVIEWER_MODEL=p/r OPSX_ARCHIVER_MODEL=p/a \
      bash adapters/dsh/install.sh --global --verify
    ```
  - The project mode is checked the same way: after `--project "$project"`, `test ! -e "$project/.opsx-controller/bin/opsx-validate"` and `test ! -e "$project/.opsx-controller/lib/plan_validator.py"` both hold.

## 6. Root installer

- [x] 6.1 Update `install.sh` to pass `--dry-run` and verify-only `--verify` through to the selected adapters, keep the adapter set and `--only` parsing unchanged, and rewrite the usage text so it states install-then-verify and the preview mode.
  - Observable result: a preview on a pristine home writes nothing, an install followed by verify exits zero, and an attributable retired copy makes verify exit non-zero.
  - Verify:
    ```
    repo=$PWD
    home=$(mktemp -d)
    env HOME="$home" bash install.sh --global --dry-run
    test "$(find "$home" -mindepth 1 | wc -l)" -eq 0
    ```
    then with `HOME="$home"` and the four `OPSX_*_MODEL` values exported:
    `bash install.sh --global` exits 0; `bash install.sh --global --verify` exits 0;
    `mkdir -p "$home/.local/bin" && cp orchestrator/opsx-plan.py "$home/.local/bin/opsx-plan"` and
    `bash install.sh --global --verify` exits non-zero naming `$home/.local/bin/opsx-plan`.

## 7. Orchestrator template and regeneration

- [x] 7.1 Remove the `"opsx-supervision": allow` entry from `adapters/opencode/agent-templates/opsx-orchestrator.md.tmpl` so its `skill` mapping denies every skill by default, then run `python3 scripts/generate-phase-agents.py`. Update the allow-list assertion in `tests/adapters/test_plan_orchestrator_contract.py` from the retired entry to the deny-only shape.
  - Observable result: the installed orchestrator grants no skill, and generation is byte-clean.
  - Verify: `python3 scripts/generate-phase-agents.py --check` exits 0; `grep -c 'opsx-supervision' adapters/opencode/agents/opsx-orchestrator.md adapters/opencode/agent-templates/opsx-orchestrator.md.tmpl` prints `0` for both files; `python3 -m unittest tests.adapters.test_plan_orchestrator_contract` passes.

## 8. Installed guidance documents

- [x] 8.1 Rewrite `adapters/dsh/support/opsx-controller-state-README.md` as authoring-only (no shim, no role files, no worker dispatch; point at plan authoring and upstream OpenSpec), and update `adapters/opencode/templates/project/AGENTS.snippet.md`, `adapters/claude-code/templates/project/CLAUDE.snippet.md`, `adapters/codex-cli/templates/project/AGENTS.snippet.md`, and `adapters/dsh/templates/project/AGENTS.snippet.md` so no snippet claims an installed artifact this change stops installing. Do not reconcile repository-level documentation (`README.md`, `AGENTS.md`, `docs/`) — that is change 8's surface.
  - Observable result: no installed guidance document names a retired executable, retired agent, or the old runtime install path.
  - Verify: this prints nothing:
    `grep -n -E 'opsx-run|opsx-watch-plan|opsx-supervise|opsx-worker-exec|opsx-dsh-worker|opsx-reviewer|\.local/bin/opsx-plan' adapters/dsh/support/opsx-controller-state-README.md adapters/opencode/templates/project/AGENTS.snippet.md adapters/claude-code/templates/project/CLAUDE.snippet.md adapters/codex-cli/templates/project/AGENTS.snippet.md adapters/dsh/templates/project/AGENTS.snippet.md`

## 9. Authorized split revalidation from the installed entry point

- [x] 9.1 Confirm no canonical-body edit is required for the split repoint: both `core/phase-agents/orchestrator.md` and `core/phase-agents/split-materializer.md` already name `opsx-validate` as the primary invocation with the checkout form only as a fallback. If implementation finds that primary invocation removed or checkout-only, edit the canonical body and regenerate; otherwise change nothing.
  - Observable result: the installed entry point runs a real validation from outside the checkout, and both rendered agents name it.
  - Verify: with the temp home from task 6, `( cd "$home" && "$home/.local/bin/opsx-validate" "$repo/openspec/plans/agent-first-architecture-overhaul-plan.md" )` exits 0, and `grep -c 'opsx-validate' adapters/opencode/agents/opsx-orchestrator.md adapters/opencode/agents/opsx-split-materializer.md` prints a positive count for both files.

## 10. Installer tests: retired-surface removal and the adapter classes

- [x] 10.1 In `tests/installer/test_installers.py`, delete `SupervisedAgentInstallerTests`, `StaleInstallDetectionTests`, `WatcherBehaviorTests`, and `CleanHomeReportDashboardTests`; rewrite `SharedInstallerHelperTests` around the validator pair, idempotence, and attribution-gated removal; rewrite `AdapterInstallerTests` around the retained inventory, absence of the retired one, verify-only divergence reporting, and the retained-role variant defaults.
  - Observable result: the two rewritten classes pass and no longer assert a retired artifact as installed.
  - Verify: `python3 -m unittest tests.installer.test_installers.SharedInstallerHelperTests tests.installer.test_installers.AdapterInstallerTests` passes.

## 11. Installer tests: project and universal classes

- [x] 11.1 Rewrite `ProjectInstallerTests`, `UniversalInstallerTests`, and `UniversalProjectInstallTests` for the validator pair instead of the project runtime: replace `_assert_shared_orchestrator_installed` and `_assert_project_runtime_installed` with validator-pair assertions, update the dsh artifact expectations to the two authoring files, and drop the project `opsx-plan` execution test along with `test_project_runtime_gitignore_ignores_lib_bin_but_not_dsh_support`'s runtime assumptions while keeping its tracked-dsh assertion.
  - Observable result: the three classes pass against the new inventory at both scopes.
  - Verify: `python3 -m unittest tests.installer.test_installers.ProjectInstallerTests tests.installer.test_installers.UniversalInstallerTests tests.installer.test_installers.UniversalProjectInstallTests` passes.

## 12. Installer tests: model-configuration wiring on a retained agent

- [x] 12.1 Repoint `ModelConfigurationWiringTests` from `agent_frontmatter("opsx-reviewer")` to `agent_frontmatter("opsx-review")`, which carries the same `OPSX_REVIEWER_MODEL` / `OPSX_REVIEWER_VARIANT` tokens and the same `xhigh` default, and keep the implementer, archiver, and orchestrator assertions unchanged.
  - Observable result: model-wiring coverage survives although `opsx-reviewer` is no longer installed, and no assertion reads a file this change stops installing.
  - Verify: `python3 -m unittest tests.installer.test_installers.ModelConfigurationWiringTests` passes.

## 13. Installer tests: preview, verdict, and attribution contract

- [x] 13.1 Add the install/verify/preview contract tests this change introduces: a preview on a pristine home creates nothing; verification on a pristine home fails naming the missing retained artifacts; verification after install exits zero; the installed `opsx-validate` runs from outside the checkout; the three shared-payload adapters plus the universal installer install an identical validator pair; and a dsh install creates neither validator file.
  - Observable result: the presence/absence exit contract, the write-nothing invariant, and the dsh exclusion are pinned by tests rather than by prose.
  - Verify: the new test class(es) pass on their own, e.g. `python3 -m unittest tests.installer.test_installers.InstallerInventoryContractTests` (name the class as implemented), and its dsh case asserts `~/.local/bin/opsx-validate` and `~/.local/lib/opsx-controller/plan_validator.py` are absent after `bash adapters/dsh/install.sh --global`.

- [x] 13.2 Add the two-tier attribution removal tests. (a) Tier 1 on a plain copied artifact: `~/.local/bin/opsx-plan` copied from `orchestrator/opsx-plan.py` is removed and reported by path. (b) Tier 1 on a **rendered** artifact — the case a raw source comparison misses: write `~/.config/opencode/agents/opsx-supervisor.md` the way the previous installer left it, by rendering `adapters/opencode/agents/opsx-supervisor.md` with `OPSX_SUPERVISOR_MODEL` substituted and its variant defaulted to `high`, assert the file carries no `Generated by scripts/generate-phase-agents.py` marker, run the installer under the same model environment, and assert the file is deleted and reported by path. (c) Tier 2: a retired path whose installed file differs from the current render but carries `# Generated by scripts/generate-phase-agents.py from …; do not edit by hand.` is removed and reported. Then assert no path-only or content-check-based attribution survives: `grep -c -E 'OPSX_RETIRED_PATH_ALLOWLIST|frontmatter-description:|literal:|directory:' lib/install-common.sh` prints `0`.
  - Observable result: both tiers are exercised, including the rendered supervised agent that neither a raw byte comparison nor the generator marker reaches, and the helper carries no fallback that attributes by path name.
  - Verify: `python3 -m unittest tests.installer.test_installers.InstallerAttributionTests` passes, and its rendered-agent case asserts the installed file existed, carried no marker, and was removed.

- [x] 13.3 Add the negative-direction and inherited-path tests. Report-and-keep cases: a still-shipped retired path whose bytes were modified (`~/.local/bin/opsx-plan` with altered content) and a rendered retired agent whose model environment has changed since the install (`~/.config/opencode/agents/opsx-supervisor.md` rendered against one `OPSX_SUPERVISOR_MODEL`, installer run against another) are each reported by both the install and `--verify`, left on disk, and still present afterwards; a tree whose only anomaly is such a file exits `0` from `--verify`, while a tree holding an attributable retired artifact exits non-zero. Inherited-path case, which must not be content-gated: write `"stale ship surface\n"` to `~/.config/opencode/agents/opsx-ship.md` and `~/.config/opencode/commands/opsx-ship.md`, run the OpenCode installer, and assert both are gone — the legacy lines remove their paths unconditionally.
  - Observable result: the installer never deletes an unattributed file, the `--verify` exit semantics (attributable present = failure, unattributed present = reported only) are pinned, and the inherited exact-path removals still delete the paths change 4 shipped them for, with arbitrary content.
  - Verify: `python3 -m unittest tests.installer.test_installers.InstallerAttributionTests` passes, including the assertion that the non-attributable file still exists, that `--verify` exits `0` for the unattributed-only tree and non-zero for the attributable-retired tree, and that both ship files were removed.

- [x] 13.4 Confirm the suites that pin inherited legacy cleanup pass: `python3 -m unittest tests.installer.test_installers.HandoffGateAgentInstallerTests` and `python3 -m unittest tests.adapters.test_retired_ship_surfaces`. The ship-removal assertions remain byte-identical to `HEAD`: seeded arbitrary content at the ship paths is removed, `_bundle_snapshot` proves no repository write, and the repository bundle is not given a ship skill. The bundle-skill inventory assertion was necessarily revised under 4.1 because the plugin bundle was narrowed to authoring skills; its revised assertion still proves that the bundle equals the declared retained authoring set and excludes all three retired skills.
  - Observable result: the archived changes' pinned ship behavior — arbitrary stale content still removed, and every installer line naming `opsx-ship` still a removal or a comment — is untouched by this change.
  - Verify: both commands exit `0`, and the ship-removal assertions are byte-identical to `HEAD`; the bundle inventory assertion is judged by the revised retained-authoring-set assertion, not by a class-wide diff count.

## 14. Retired install-surface assertions in the other suites

- [x] 14.1 Delete the installer-driven `InstalledAgentSurfaceTests` class in `tests/supervisor/test_agent_contracts.py` (its supervised-agent, supervision-skill, and service-tool assertions), keeping the source-contract tests in that module, and invert `ServiceInstallationPathTests.test_adapter_installers_have_no_service_logic` in `tests/supervisor/test_supervision_service.py` so it asserts no adapter installer references `scripts/install-orchestrator.sh`. Confirm `tests/adapters/test_opsx_dsh_worker.py` and `tests/adapters/test_dsh_role_instructions.py` need no change because they read source paths, not installed output.
  - Observable result: no test in either suite asserts that a retired artifact is installed.
  - Verify: `python3 -m unittest tests.supervisor.test_agent_contracts tests.supervisor.test_supervision_service tests.adapters.test_opsx_dsh_worker tests.adapters.test_dsh_role_instructions` passes.

## 15. Gates

- [x] 15.1 Run both suites and OpenSpec validation, and confirm the worktree contains only this change's intended edits.
  - Observable result: the full test suites and the specification validation are green.
  - Verify: `python3 -m unittest discover -t . -s tests` and `node tests/opencode/test-opsx-usage-emitter.js` pass; `node_modules/.bin/openspec validate replace-legacy-installation-with-native-inventory --strict` or `openspec validate replace-legacy-installation-with-native-inventory --strict` exits 0; `git status --porcelain` shows only implementer, documentation, test, template, generated-agent, and plugin-bundle paths.

## 16. Carry-forward record

- [x] 16.1 Record, in this change's own artifacts, the pre-existing content-blind legacy cleanup this change inherits rather than fixes. Origin `retire-opsx-ship-conductor` (archived at `1206d20`) and `remove-legacy-command-surfaces`. Locus: the ship agent, command, and skill paths, the `opsx-drive` command and skill directories, the five superseded commands (`opsx-author.md`, `opsx-archive-no-prompt.md`, `opsx-verify-auto.md`, `opsx-review.md`, `opsx-drive.md`), and the nested `opsx-controller.md`, each removed by the inherited unconditional `rm -f` / `rm -rf` lines. Observed: those paths are deleted unconditionally, with no content attribution, so a file an operator placed exactly at one of them is destroyed. Required: such a file is reported and preserved when unattributable. `blocks-later-change: no`. Disposition: `carry-forward` — resolving it means amending the archived changes' pinned tests (`tests/installer/test_installers.py::HandoffGateAgentInstallerTests` writes `"stale ship surface\n"` at the ship paths and asserts removal, and `tests/adapters/test_retired_ship_surfaces.py` restricts installer lines naming `opsx-ship`), which is reopening archived work and out of scope here. This task changes no installer line and no test: it makes the record precise in `design.md` ("The recorded legacy-exact-path exception"), `proposal.md` (Impact), and the plan's scoped success parameter.
  - Observable result: the artifacts state the exception as pre-existing and inherited, name both originating changes, say plainly that a file at one of those paths can be deleted, and record that closing it is carried forward.
  - Verify: from the repository root, `grep -c 'pre-existing, content-blind behavior inherited from archived changes' openspec/changes/replace-legacy-installation-with-native-inventory/design.md` prints `1`; `grep -c 'retire-opsx-ship-conductor' openspec/changes/replace-legacy-installation-with-native-inventory/proposal.md` prints a positive count; and `grep -c 'whose cleanup this change introduces' openspec/plans/agent-first-architecture-overhaul-plan.md` prints `1`.
