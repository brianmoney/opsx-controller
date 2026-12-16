# Adapter Reference

The OpenCode `opsx-orchestrator` is the sole execution authority. It conducts
plans and already-authored changes; upstream OpenSpec owns per-change propose,
apply, archive, and verify. See [plan authoring](../core/plan-authoring.md).

## Adapter support

| Adapter | Support and installed surfaces | Execution |
|---|---|---|
| OpenCode | Supported execution adapter: eight native agents, `opsx-plan` authoring command, `opsx-controller` skill, shared validator pair. | Executes through `opsx-orchestrator`. |
| Claude Code | **Authoring only**: `opsx-plan-author`, `opsx-plan` and `opsx-controller` skills, and support docs. | Does not dispatch plan execution. |
| Codex CLI | **Authoring only**: plugin/skill bundle and support docs. | Does not dispatch plan execution. |
| DSH | Authoring documentation only: global `~/.config/opsx-controller/dsh/{README.md,plan-authoring.md}`, project `.opsx-controller/dsh/`. | Unsupported; no executable and no validator. |

## OpenSpec CLI baseline

The supported baseline is **OpenSpec CLI 2.3.0 or newer**. OpenSpec 2.x installs
workflow skills only — it deletes the 1.x `/opsx:*` command files — into one
shared `.agents/skills/` folder, which this repository keeps project-scoped and
ignores. Migrate a checkout in this order:

1. **Upgrade every host first:** `npm install -g @fission-ai/openspec@2.3.0` on
   each maintainer host, before running `openspec update` anywhere.
2. **Preview:** `openspec update --dry-run --json`, then read the reported adds
   and deletes.
3. **Keep project scope:** run `openspec update` in a terminal and answer
   "Keep in this project". `openspec/config.yaml` is the authority either way
   and carries `skillsScope: project` under `schema: spec-driven`; the resulting
   `.claude/skills/openspec-*` links point into `.agents/skills/`.

The OpenCode `opsx-implementer` reads its apply guidance from
`.agents/skills/openspec-apply-change/SKILL.md` first — project scope, then home
scope — and falls back to the 1.x `opsx-apply.md` command paths for checkouts on
hosts not yet migrated. Its `external_directory` map allows
`~/.agents/skills/**` for the home-scope read.

## Native agent generation

Eight native OpenCode roles are generated from canonical bodies in
`core/phase-agents/`, templates, and committed outputs. Edit the canonical
bodies/templates and use `python3 scripts/generate-phase-agents.py`; `--check`
detects drift.

## Install

The retained global inventory is `~/.local/bin/opsx-validate` and
`~/.local/lib/opsx-controller/plan_validator.py`; project scope retains
`.opsx-controller/{bin/opsx-validate,lib/plan_validator.py}`. Clients whose
agent shells do not include `~/.local/bin` on `PATH`, such as an OpenCode
background server, resolve the installed global entry point directly at
`~/.local/bin/opsx-validate`; the validator's own shim resolves its module
from that location. OpenCode also
retains its eight agents, `opsx-controller` skill, `opsx-plan` command, and
support files. DSH retains only its documentation pair listed above.

Retired artifacts are removed only when attributable, using two tiers in order:
byte-for-byte comparison against re-rendered source, then the generated marker
from `scripts/generate-phase-agents.py`. For a retired directory, every regular
file must be attributed; otherwise the tree is kept. Diagnostics include
`Removed attributed:`, `Unattributed; keeping:`, `Verify: unattributable, kept`,
`Verify: retired artifact present`, and `Verify: retained artifact missing`.
`--verify` reports and keeps a source-absent legacy artifact and exits zero; an
attributable retired artifact present or a missing retained artifact exits
non-zero.

Inherited exception (no content check): OpenCode unconditionally deletes
`commands/{opsx-author,opsx-archive-no-prompt,opsx-verify-auto,opsx-review,opsx-drive,opsx-ship}.md`
and `agents/{opsx-controller,opsx-ship}.md`; Claude Code and Codex CLI
unconditionally delete `skills/opsx-{drive,ship}` (also in the Codex plugin
bundle). A colliding user file at these exact paths is deleted.

### Upgrading from an older install

A pre-retirement `opsx-plan` with no repository source is reported
`unattributable, kept`; `--verify` exits zero and **no gate flags this dead
command**, so it can remain on `PATH`. Remove it manually; use the relevant
scope's paths:

```sh
rm -f ~/.local/bin/opsx-plan ~/.local/bin/opsx-run ~/.local/bin/opsx-watch-plan \
  ~/.local/bin/opsx-supervise ~/.local/bin/opsx-worker-exec ~/.local/bin/opsx-dsh-worker
rm -rf ~/.local/lib/opsx-controller/lib/orchestrator ~/.local/lib/opsx-controller/lib/supervisor
rm -rf .opsx-controller/bin/opsx-plan .opsx-controller/lib/orchestrator .opsx-controller/lib/supervisor
```

After manual removal, `--verify` still exits zero. The legacy
`lib/models/__pycache__` residue is likewise kept because it is unattributable;
remove it manually if present.

## Model configuration and observability

See [README model configuration](../README.md#model-configuration) for the
configuration precedence and seeding rule. Worker-level token/cost attribution
may be unavailable and is reported `not reported`, never estimated.
