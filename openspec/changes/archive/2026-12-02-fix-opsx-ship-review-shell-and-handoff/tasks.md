# fix-opsx-ship-review-shell-and-handoff Tasks

Acceptance surface ids refer to the enumeration in `design.md`
(`E*` error taxonomy, `S*` scope/registry, `P*` parity, `G*` guards).

## 1. Canonical conductor body

- [x] 1.1 Add a `## Delegated shell instructions` section to `core/commands/opsx-ship.md` stating the positive form (name the venv interpreter by absolute path, e.g. `<repo>/.venv/bin/python -m pytest`, or the repository's documented command), the forbidden forms (`source` of an activation script, `bash -c`, `sh -c`, `eval`, `env` used to reach a permitted-looking form), and the prohibition on proposing any change to an agent's permission rules. **Check:** the section exists and the body states both the interpreter-path form and each forbidden form (`grep -n "Delegated shell instructions" core/commands/opsx-ship.md`).
- [x] 1.2 Add the dispatch-time rule that the conductor checks the form it intends against the target child's configured deny rules before dispatching, and never instructs a child to run a command that child's configuration denies. **Check:** the body names "configured" deny rules and states the pre-dispatch check in prose that survives whitespace normalization (covers `E4`, `P5`).
- [x] 1.3 Add the permission-denial recovery path to the gates: record the child and the denied command, re-dispatch the same work once in a permitted form, make a second denial terminal by recording the gate as unqualified and stopping, and never widen permissions, edit a child's configuration, or substitute a wider-permission agent. **Check:** the body states all four: the record, the single permitted re-dispatch, the terminal second denial with its unqualified-gate outcome, and the three prohibitions (covers `E4`).
- [x] 1.4 Add a lifecycle stage `**Commit and archive**` before the archive move and a `**Handoff**` stage after it, so the ordered list reads resolve → author → validate → apply → verify → review → commit and archive → handoff. **Check:** the numbered list contains a commit-and-archive entry whose index is lower than the archive move's and a handoff entry after it (covers `E1`, `E2`).
- [x] 1.5 State in the commit-and-archive stage that the archive dispatch carries authority to commit and stage the accepted implementation paths with the archive move and synced specs, and that delivery is local-only: the conductor never instructs any delegate to push, open a pull request, or merge. **Check:** the body states the commit-and-staging instruction affirmatively, states the no-push/no-PR/no-merge prohibition as its own rule, and never frames push as something a delegate is told to withhold (covers `E2`).
- [x] 1.6 Add a fail-closed gate bullet requiring the accepted implementation paths to be present in `HEAD` before any conclusion claim, and requiring an archive `status: blocked` record with pending implementation paths to stop the run and be carried into the ledger and the operator report with its reason, pending paths, and triage. **Check:** the gates section names `implementation_paths`, `HEAD`, and the blocked-record fields (covers `E1`, `E2`, `E5`).
- [x] 1.7 Add the handoff gate bullet requiring the archive record's final `HEAD`, per-path content proof, plan proof (when a plan is named), and tracked worktree status, plus an independent read-only confirmation of the final `HEAD` and each accepted path's tree entry. **Check:** the body states that the record's own match result is not the only evidence (covers `E5`, `P5`).
- [x] 1.8 Add the review-gate authority bullet: only a fresh dispatch of the read-only reviewer worker clears the review gate; a delegate without that read-only configuration supplies supporting context only; an unqualified or blocked review gate is never reported as proved. **Check:** the body states the read-only reviewer as the sole gate clearer and forbids reporting an unqualified gate as proved (covers `E3`, `E6`).
- [x] 1.9 Extend the `## Final report` delegation ledger with the commit identity, the handoff record (final `HEAD`, implementation paths, per-path proof outcome, plan proof outcome, tracked worktree status), the unqualified gates, and every delegated permission denial with the denied command text. **Check:** each of the five items appears as a ledger entry in the final-report list (covers `E3`, `E4`, `E5`).

## 2. Surfaces

- [x] 2.1 Run `python3 scripts/generate-phase-agents.py` and confirm it rewrites exactly the four command/skill surfaces plus the agent outputs, with no unexpected file added or removed. **Check:** `git status --short` lists only expected paths and the generator reports its normal written-file count (covers `P1`, `S3`).
- [x] 2.2 Mirror the amended canonical body into `adapters/opencode/agents/opsx-ship.md`, preserving that file's hand-authored frontmatter and its `tools:` denylist unchanged. **Check:** the body after the `# Drive one OpenSpec change to conclusion` marker equals `core/commands/opsx-ship.md` (covers `P2`); `grep -c "bash: deny" adapters/opencode/agents/opsx-ship.md` still returns 1.
- [x] 2.3 Regenerate the plugin bundle copy with `bash adapters/codex-cli/install.sh --plugin`. **Check:** `cmp adapters/codex-cli/skills/opsx-ship/SKILL.md adapters/codex-cli/plugin/skills/opsx-ship/SKILL.md` exits 0 (covers `P3`).
- [x] 2.4 Confirm client neutrality on the canonical body and the neutral command surface. **Check:** none of `_FORBIDDEN_TOKENS` (`CLAUDE.md`, `DeepSeek Harness`, `dsh-worker`, `opencode`, `OpenCode`, `Claude`, `Codex`) appears in `core/commands/opsx-ship.md` or `adapters/opencode/commands/opsx-ship.md` (covers `P4`).

## 3. Tests

- [x] 3.1 Extend `tests/adapters/test_ship_command_surfaces.py` with assertions that the canonical body states the interpreter-path form, the `source`-preamble prohibition, the review-gate authority, the commit-and-archive stage, and the handoff gate. **Check:** the new test method fails against the pre-change body and passes after it (covers `P5`, `G2`).
- [x] 3.2 Extend the same file with a negative assertion that the canonical body contains no instruction to run `source .venv/bin/activate`. **Check:** the assertion is present and passes; a reintroduced preamble makes it fail (covers `P4`, `G2`).
- [x] 3.3 Confirm `tests/adapters/test_ship_conductor_contract.py` needs no change: the conductor still denies editing, denies all shell, exposes no bash allow pattern, and allows the task facility. **Check:** the file is unmodified in the diff and passes (covers `G3`).
- [x] 3.4 Run both adapter test files. **Check:** `python3 -m unittest tests.adapters.test_ship_command_surfaces tests.adapters.test_ship_conductor_contract` exits 0 (covers `G2`, `G3`).

## 4. Validation

- [x] 4.1 Run the drift gate. **Check:** `python3 scripts/generate-phase-agents.py --check` exits 0 and reports every generated file up to date (covers `G1`).
- [x] 4.2 Run the full Python suite. **Check:** `python3 -m unittest discover -t . -s tests` exits 0 (covers `G4`).
- [x] 4.3 Run the Node usage-emitter suite. **Check:** `node tests/opencode/test-opsx-usage-emitter.js` exits 0 (covers `G4`).
- [x] 4.4 Validate the change and the repository specs. **Check:** `openspec validate fix-opsx-ship-review-shell-and-handoff --strict` exits 0, then `openspec validate --all --strict` exits 0 (covers `G5`, `S1`, `S2`).
