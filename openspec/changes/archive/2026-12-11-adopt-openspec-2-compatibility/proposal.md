## Why

This repository is being moved to OpenSpec CLI 2.3.0, and 2.x changes three
things this repository depends on:

- It installs workflow **skills only**. `openspec update` deletes the 1.x
  `/opsx:*` command files, including `.opencode/commands/opsx-apply.md`.
- It writes those skills to one shared `.agents/skills/` folder.
- It reports long requirement text and placeholder Purposes as warnings, and
  `--strict` fails on warnings.

The corpus work that the third point once demanded is already delivered. The
main specs are green on 2.3.0 today: `openspec validate --all --strict` exits 0
with `Totals: 29 passed, 0 failed (29 items)` and no findings of any kind — no
over-length requirement, no placeholder Purpose. The 98 over-length
requirements and 5 placeholder Purposes that once failed that gate were fixed
by the merged twelve-change series planned in
`openspec/plans/requirement-length-plan.md`, whose archives are
`openspec/changes/archive/2026-12-1*-condense-*`. Those capabilities are owned
by that series.

Four things this repository owns are still wrong on this host:

- `openspec/config.yaml` holds only `schema: spec-driven`; there is no
  `skillsScope: project`.
- `.gitignore` ignores `/.opencode/`, `/.claude/`, and `/.codex/`, but not
  `/.agents/`.
- `adapters/opencode/agent-templates/opsx-implementer.md.tmpl` never mentions
  `.agents/skills/openspec-apply-change`, so the implementer loses upstream
  apply guidance the moment a 2.x `openspec update` deletes the command files.
- 31 occurrences of retired upstream names remain across eight tracked files.
  Colon forms, `/opsx:propose`, `/opsx:apply`, `/opsx:archive`:
  `adapters/claude-code/templates/project/CLAUDE.snippet.md` (3),
  `core/plan-authoring.md` (3),
  `adapters/codex-cli/plugin/opsx-controller/plan-authoring.md` (3), and
  `plugins/opsx-controller/skills/opsx-plan/SKILL.md` (3). Hyphen forms,
  `/opsx-propose`, `/opsx-apply`, `/opsx-archive`:
  `adapters/opencode/templates/project/AGENTS.snippet.md` (3), plus the
  OpenCode line of both `plan-authoring.md` copies (3 each). Codex forms,
  `$openspec-apply` and `$openspec-archive`:
  `adapters/codex-cli/templates/project/AGENTS.snippet.md` (4), both
  `plan-authoring.md` copies (2 each, since `$openspec-propose` is already a
  valid 2.x name), and `adapters/codex-cli/skills/opsx-plan/SKILL.md` and
  `adapters/codex-cli/plugin/skills/opsx-plan/SKILL.md` (1 each). `README.md`
  and `docs/` hold none of these names; they carry no retired occurrence
  today.

Left alone, the upgrade silently strips apply guidance from the OpenCode
implementer, and shipped guidance keeps naming commands that 2.x deleted.

## What Changes

- **Supported baseline.** Declare OpenSpec CLI 2.3.0 or newer as the
  supported baseline. Document the operator migration: upgrade the CLI on
  every host, preview with `openspec update --dry-run`, then run
  `openspec update` and keep skills in project scope.
- **Project-scope skills.** Record `skillsScope: project` in
  `openspec/config.yaml` and ignore `/.agents/` in `.gitignore`, alongside the
  already-ignored `/.claude/`, `/.opencode/`, and `/.codex/`.
- **OpenCode implementer.** Resolve upstream apply guidance from the
  `openspec-apply-change` skill first: project `.agents/skills/`, then home
  `.agents/skills/`. Keep the legacy `opsx-apply.md` command paths as
  fallbacks. Edit the template and regenerate. Never hand-edit the generated
  agent.
- **Shipped guidance.** Replace every retired upstream name with its 2.x
  spelling. The colon forms `/opsx:propose`, `/opsx:apply`, and
  `/opsx:archive` become `/openspec-propose`, `/openspec-apply-change`, and
  `/openspec-archive-change`, in the Claude Code project snippet, the
  `opsx-plan` plugin skill, and the Claude Code line of both `plan-authoring`
  copies. The hyphen forms `/opsx-propose`, `/opsx-apply`, and `/opsx-archive`
  become the same three names in the OpenCode project snippet and the OpenCode
  line of both `plan-authoring` copies. The already-wrong Codex names
  `$openspec-apply` and `$openspec-archive` become `$openspec-apply-change`
  and `$openspec-archive-change` in the Codex project snippet and both Codex
  `opsx-plan` skill copies. A scan test over `adapters/`, `core/`, and
  `plugins/` covers all three name families.

Nothing here is **BREAKING** for plan authors or for the native agents'
contracts. The operator-visible upstream command names change. That is
upstream's breaking change, and this change only follows it.

**Scope note.** An earlier revision of this change also carried the corpus
rewrite: replacing 5 placeholder Purposes and condensing 98 over-length
requirements across 22 capabilities through apply-time `MODIFIED` deltas. Those
tasks were removed from this change because the series planned in
`openspec/plans/requirement-length-plan.md` landed the same work first. This
change therefore authors no `MODIFIED` deltas, and it changes no other
capability's specification text.

## Capabilities

### New Capabilities

- `openspec-cli-compatibility`: the supported OpenSpec CLI baseline,
  project-scope skill placement, skill-first apply-guidance resolution, 2.x
  skill naming in shipped guidance, and the requirement that the main specs
  stay green under that baseline. The capability records this repository's own
  compatibility obligations; it does not restate or rewrite any other
  capability's requirements.

## Impact

- **Config and ignore rules:** `openspec/config.yaml`, `.gitignore`.
- **Implementer agent:**
  - Template: `adapters/opencode/agent-templates/opsx-implementer.md.tmpl`,
    including its `permission.external_directory` frontmatter, which gains a
    `~/.agents/skills/**` allowance beside the existing
    `~/.config/opencode/**` entries.
  - Regenerated output: `adapters/opencode/agents/opsx-implementer.md`.
- **Docs and plugin:**
  - `adapters/claude-code/templates/project/CLAUDE.snippet.md`
  - `adapters/opencode/templates/project/AGENTS.snippet.md`
  - `adapters/codex-cli/templates/project/AGENTS.snippet.md`
  - `core/plan-authoring.md`
  - `adapters/codex-cli/plugin/opsx-controller/plan-authoring.md`
  - `plugins/opsx-controller/skills/opsx-plan/SKILL.md`
  - `adapters/codex-cli/skills/opsx-plan/SKILL.md`
  - `adapters/codex-cli/plugin/skills/opsx-plan/SKILL.md`
  - `README.md` and `docs/adapters.md`, for the baseline and migration note.
- **Tests:** `tests/adapters/test_native_agent_inventory.py` for the agent
  lookup order and permission map, plus a new
  `tests/adapters/test_shipped_command_names.py` scanning `adapters/`, `core/`,
  and `plugins/` for all three retired name families.
- **Specs:** one new capability, `openspec-cli-compatibility`, through this
  change's single delta.
- **No other capability's specification text is touched by this change.** The
  22 capabilities whose 98 requirements and 5 Purposes were rewritten to
  satisfy `--strict` are owned by the archived series planned in
  `openspec/plans/requirement-length-plan.md` and stored under
  `openspec/changes/archive/2026-12-1*-condense-*`.
- **Operator environment (out of band):** upgrade the CLI with
  `npm install -g @fission-ai/openspec@2.3.0`. Node 22.20.0 or newer is
  required; this host runs v24.4.1. Then run `openspec update` in each
  checkout. This host already runs 2.3.0; the remaining maintainer hosts are
  migrated by hand. Maintainers redeploy with `bash install.sh --global`, then
  check with `bash install.sh --global --verify`.
