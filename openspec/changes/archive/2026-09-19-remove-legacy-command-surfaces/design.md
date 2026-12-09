## Context

See `proposal.md - Why`. Three adapter installers already deploy their
surfaces from source directories into global (`$HOME/...`), project, and (for
Codex and the shared plugin) bundle roots. Because installers are additive,
files removed from source would otherwise persist in any destination that was
installed before this change. The OpenCode installer already removes the
nested agent path (`opsx-controller.md`) separately from command files, so the
cleanup step must cover command files, the nested agent, and skill
directories.

## Goals / Non-Goals

**Goals:**

- Make the trimmed surface the only reachable one in both fresh installs and
  reinstalls over an older deployment.
- Keep the removal idempotent and non-fatal when a destination never had the
  legacy files.
- Leave supported surfaces (worker agents, plan-level commands, `opsx-run`,
  plan-authoring reference) untouched.

**Non-Goals:**

- Removing the orchestrator's legacy drive mode or the `invoke`/`max_attempts`
  config keys (a separate change).
- Building Codex CLI direct dispatch.
- Editing vendored upstream `.claude/skills/openspec-*` skills.

## Decisions

- **Cleanup before copy, not after.** Each installer removes stale legacy
  paths first, then copies supported files, so a copy failure cannot leave a
  half-cleaned destination. Chosen over cleaning after copy because the
  supported install is the success path that must be atomic-ish.
- **`rm -f` for files, `rm -rf` for directories.** Command files and the
  nested agent are files; drive skills are directories. Using `-f`/`-rf`
  keeps the step idempotent on destinations that never had them, avoiding a
  `set -e` abort.
- **Explicit path list over glob.** The OpenCode cleanup iterates a named list
  of legacy command filenames rather than globbing `opsx-*.md`, so a future
  supported command cannot be deleted by accident. Alternative considered:
  glob-based pruning — rejected as unsafe.
- **Spec drift fixed in the same change.** The base spec still states the
  manual `/opsx-drive` surface remains available; the delta removes that
  requirement so the durable contract matches the deleted files.

## Risks / Trade-offs

- [Stale copies in exotic install roots not covered by an installer] →
  Cleanup runs in every mode (`--global`, `--project`, `--plugin`); operators
  with bespoke destinations must delete the paths manually.
- [A plugin bundle regenerated without clearing its `skills/` directory could
  keep a stale `opsx-drive` path] → The Codex plugin path removes
  `skills/opsx-drive` before regenerating the bundle.
- [Spec removal of the manual drive requirement surprises operators still
  using it] → `opsx-run <change-id>` is the documented replacement and the
  migration note is recorded in the delta spec.
