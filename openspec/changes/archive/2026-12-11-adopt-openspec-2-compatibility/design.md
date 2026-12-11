## Context

See proposal.md, Why. Current state that shapes the approach:

- **OpenSpec version.** This host already runs CLI 2.3.0. `.claude/`,
  `.opencode/`, and `.codex/` are gitignored, so the generated OpenSpec skills
  and commands were never tracked. Hosts not yet migrated still generate 1.x
  command files.
- **Baseline validation.** `openspec validate --all --strict` is green on
  2.3.0: exit 0, `Totals: 29 passed, 0 failed (29 items)`, and no findings of
  any kind. The 29 items are 28 main specs plus this active change. The 98
  over-length requirements and 5 placeholder Purposes that once made this gate
  red were fixed by the archived requirement-length series
  (`openspec/plans/requirement-length-plan.md`).
- **Archiver.** The archiver (`core/phase-agents/archiver.md`) syncs deltas
  and moves the change directory itself. It never invokes `openspec archive`.
  So 2.3 putting `openspec archive` merging into maintenance mode, and the
  newer CLI archive refusals, do not affect this repository.
- **Implementer.** The OpenCode implementer template has `skill: deny`, and
  its `permission.external_directory` map is `"*": deny` with only
  `~/.config/opencode/**` allowances. It reads the apply prompt by exact path
  from three `opsx-apply.md` locations, and continues when none exists. After
  a 2.x `openspec update` none exist, so the implementer would run without
  upstream apply guidance and report no error.
- **Codex installer.** The project-mode Codex installer
  (`adapters/codex-cli/install.sh`) already installs `opsx-controller` and
  `opsx-plan` into `<project>/.agents/skills/`. That is the same folder
  OpenSpec 2.x uses.
- **Other `.changes` metadata.** `.openspec.yaml` keys (`schema`, `created`,
  `skip_specs`), task markers, and delta file placement already satisfy the
  1.10–2.3 rules.

## Goals / Non-Goals

**Goals:**

- The repository's documented, tested surface matches OpenSpec 2.3.0:
  skills-only installs, one shared `.agents/skills/` folder, and 2.x skill
  names in every shipped payload.
- `openspec validate --all --strict` stays green on the baseline: exit 0 with
  no findings.
- The OpenCode implementer keeps reading upstream apply guidance after
  upgrade.
- Shipped guidance names only commands and skills that exist under 2.x.

**Non-Goals:**

- Adopting the 2.3 `lifecycle:` hooks. They overlap with orchestrator gates
  and deserve their own change.
- Switching to global skill scope.
- Rewriting main-spec requirement text. The corpus rewrite is delivered by the
  archived requirement-length series, so this change authors no `MODIFIED`
  deltas and no Purpose edits.
- Retiring capabilities that describe retired runtime surfaces, such as
  `plan-operator-cli`, `plan-manifest-lifecycle`, and
  `bounded-compile-prompt-context`. Retirement is a separate decision.
- Relaxing `--strict` or filtering warning codes in any gate.

## Decisions

### 1. This change carries no main-spec deltas

An earlier revision of this change planned to replace 5 placeholder Purposes
and condense 98 over-length requirements across 22 capabilities, one
apply-time `MODIFIED` delta per capability. That work is gone from this change:

- the archived series planned in `openspec/plans/requirement-length-plan.md`
  (twelve changes under `openspec/changes/archive/2026-12-1*-condense-*`)
  rewrote those 22 capabilities for real, in the main specs, under `--strict`,
  and landed first;
- re-authoring the same text as deltas here would duplicate already-merged
  requirements and make every review compare against specs that have moved
  since this change was written;
- the release gate is already green without this change, so the corpus work
  buys nothing here.

Consequences: this change authors no `## MODIFIED Requirements` blocks, edits
no main-spec Purpose, and changes no other capability's text. Its only delta is
one `## ADDED Requirements` block under the new `openspec-cli-compatibility`
capability. If a corpus finding ever reappears, it belongs to a new corpus
change, not to this one.

### 2. Keep project-scope skills, untracked

`openspec update` is answered with "Keep in this project". This writes
`skillsScope: project` to the tracked `openspec/config.yaml`.

`.gitignore` gains `/.agents/`, matching today's treatment of generated tool
folders. Tracking `.agents/` would commit upstream-owned, version-specific
files and symlinks.

This is safe alongside the Codex project installer. OpenSpec replaces only
its own built-in skill folders (`openspec`, `openspec-*`), so `opsx-*`
folders in the same directory are untouched.

### 3. Skill-first apply-guidance lookup, legacy paths kept

The implementer template lists exact Read candidates in this order:

1. `<repo>/.agents/skills/openspec-apply-change/SKILL.md`
2. `<expanded-home>/.agents/skills/openspec-apply-change/SKILL.md`
3. The three existing `opsx-apply.md` paths.

It continues when none exists. Read-by-path keeps `skill: deny` intact, so
the Skill tool permission does not change.

**Candidate 2 crosses the agent's external-directory boundary, and that
boundary is part of this contract.** The implementer frontmatter denies every
external directory (`"*": deny`) except `~/.config/opencode/**`, so a read
under `~/.agents/skills/**` matches the deny rule alone. Listing candidate 2
without widening that map would advertise a lookup step that can never
succeed: the agent would fall through to the legacy paths, find nothing after
a 2.x update, and continue silently — the same guidance loss this change
exists to prevent, only quieter. The template therefore also adds
`"~/.agents/skills/**": allow` beside the existing entries. Every existing
entry stays, `"*": deny` stays, and `skill: deny` stays, because the widened
permission is a path read and does not grant the Skill tool. The map is
asserted by test (task 2.3), not only by the template edit, so a later
re-tightening breaks the gate instead of silently restoring the miss.

Legacy paths stay because checkouts on hosts not yet migrated still have
1.x command files.

Only the template and the generated output change. The canonical body
`core/phase-agents/implementer.md` does not mention the apply prompt.

## Risks / Trade-offs

- **[Host still on 1.x after the repo records `skillsScope: project`]** →
  1.x does not know the key or the `.agents/skills/` layout. Mitigation:
  upgrade every host before merging, as upstream advises. This host is already
  on 2.3.0; the rest are a manual step.
- **[`openspec update` replaces an edited built-in skill folder]** →
  Mitigation: run `openspec update --dry-run` first. No in-repo edits to
  OpenSpec skills exist, because they are untracked and generated.
- **[The change's own delta turns the release gate non-green]** → Mitigation:
  the delta admits only ADDED requirements under a new capability, so it
  cannot alter an existing spec's text, and the post-archive `--all --strict`
  task re-confirms the green baseline rather than establishing it.

## Migration Plan

1. Upgrade the CLI on every host:
   `npm install -g @fission-ai/openspec@2.3.0`.
2. In each checkout, run `openspec update --dry-run`, then `openspec update`
   in a terminal, and choose "Keep in this project".
3. Apply this change's tasks, then redeploy with
   `bash install.sh --global`, followed by `bash install.sh --global --verify`.
4. **Rollback:**
   - `npm install -g @fission-ai/openspec@1.9.0`.
   - `git revert` the change's commits.
   - Re-run `openspec update` to restore the 1.x command files.
