## 1. Delete legacy OpenCode surfaces

- [x] 1.1 Delete `adapters/opencode/commands/opsx-author.md`, `opsx-archive-no-prompt.md`, `opsx-verify-auto.md`, `opsx-review.md`, and `opsx-drive.md`
- [x] 1.2 Delete `adapters/opencode/agents/opsx-controller.md`
- [x] 1.3 Confirm `adapters/opencode/commands/opsx-plan.md` and the worker agents (`opsx-implementer`, `opsx-reviewer`, `opsx-archiver`) remain

## 2. Delete legacy skill surfaces

- [x] 2.1 Delete `adapters/claude-code/skills/opsx-drive/`
- [x] 2.2 Delete `adapters/codex-cli/skills/opsx-drive/` and its `agents/openai.yaml`
- [x] 2.3 Delete `plugins/opsx-controller/skills/opsx-drive/`
- [x] 2.4 Remove the Codex plugin-packaging path for `opsx-drive` in `adapters/codex-cli/install.sh`

## 3. Installer stale-surface cleanup

- [x] 3.1 Add a `rm -f` cleanup loop for the deleted OpenCode command filenames and `rm -f` for the nested agent in `adapters/opencode/install.sh`
- [x] 3.2 Add `rm -rf "$dest_root/opsx-drive"` cleanup to global and project modes in `adapters/claude-code/install.sh`
- [x] 3.3 Add `rm -rf "$dest_root/opsx-drive"` cleanup to global and project modes and `rm -rf "$plugin_dir/skills/opsx-drive"` to the plugin path in `adapters/codex-cli/install.sh`

## 4. Tests

- [x] 4.1 Remove the opsx-drive contract tests from `tests/orchestrator/test_opsx_plan.py` that pin the deleted surfaces
- [x] 4.2 Update `tests/installer/test_installers.py` to assert stale legacy commands, the nested agent, and drive skills are removed on reinstall for all three adapters, and that the Codex plugin bundle contains no `opsx-drive`

## 5. Spec drift

- [x] 5.1 Confirm the `plan-driven-opencode-execution` delta removes the stale manual-`/opsx-drive` requirement and names `opsx-run` as the migration
- [x] 5.2 Confirm the Claude Code and Codex delta specs cover the plugin-bundle exclusion and the global/project/plugin stale-removal contract
- [x] 5.3 Run `openspec validate remove-legacy-command-surfaces --strict`

## 6. Verification

- [x] 6.1 Confirm `grep -rn "opsx-drive\|opsx-author\|opsx-verify-auto\|opsx-archive-no-prompt" adapters/ plugins/` returns only intentional stale-cleanup references
- [x] 6.2 Run each installer against a temporary project directory and confirm it exits clean
- [x] 6.3 Run `python3 -m unittest discover -t . -s tests` from the repository root
- [x] 6.4 Run `node tests/opencode/test-opsx-usage-emitter.js` from the repository root
- [x] 6.5 Run `openspec validate --all`
