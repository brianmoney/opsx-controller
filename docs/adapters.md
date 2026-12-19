# Adapter Reference

The `opsx-orchestrator` role is the sole execution authority and is rendered in
both clients: as the OpenCode native agent and as the DSH `OPSX Orchestrator`
mode preset. It conducts plans and already-authored changes; upstream OpenSpec
owns per-change propose, apply, archive, and verify. See
[plan authoring](../core/plan-authoring.md).

## Adapter support

| Adapter | Support and installed surfaces | Execution |
|---|---|---|
| OpenCode | Supported execution adapter: eight native agents, `opsx-plan` authoring command, `opsx-controller` skill, shared validator pair. | Executes through `opsx-orchestrator`. |
| Claude Code | **Authoring only**: `opsx-plan-author`, `opsx-plan` and `opsx-controller` skills, and support docs. | Does not dispatch plan execution. |
| Codex CLI | **Authoring only**: plugin/skill bundle and support docs. | Does not dispatch plan execution. |
| DSH | Supported execution adapter: the selectable `OPSX Orchestrator` mode, seven worker presets, a read-only `opsx-explore` scout, and support docs in the generated `opsx-modes/` bundle. | Executes through the selected `OPSX Orchestrator` mode. |

## DSH OPSX modes

DSH executes plan-level and standalone change work through agent presets shown
as modes in the session picker. The installed bundle declares:

- `OPSX Orchestrator` (`opsx-orchestrator`) — the plan-level conductor, with
  read/search tools, `ask_user_question`, and fixed-preset delegation tools;
- `OPSX Change Writer`, `OPSX Implementer`, `OPSX Split Materializer`,
  `OPSX Review`, `OPSX Integration Auditor`, `OPSX Repo Hygiene`, and
  `OPSX Archiver` — the worker presets; and
- `OPSX Explore` (`opsx-explore`) — the read-only scout, rendered only for DSH.

The bundle is generated from the same canonical bodies as the OpenCode agents
under `core/phase-agents/`. The mode guard denies tools outside each preset's
allowlist, denies worker delegation, and denies mutating shell commands in
read-only modes. Read-only shell access permits only a narrow allowlist of
inspection commands and refuses redirection, metacharacters, and wrappers. The
orchestrator has no write or shell tool; its session keeps the model selected
in DSH. Each delegation tool fixes its child preset and carries the resolved
`[adapters.dsh]` role model: `implementer` for change-writer, implementer, and
split-materializer; `reviewer` for review; `archiver` for archiver; and
`controller` for integration-auditor, repo-hygiene, and explore. DSH installs
no validator and edits no profile file.

The adapter installs the bundle under the scope's support directory:

```text
~/.config/opsx-controller/dsh/          # --global
.opsx-controller/dsh/                   # --project <path>
  README.md
  plan-authoring.md
  opsx-modes/
    package.json
    cordis.patch.yml
    index.js
    modes/opsx-*.md
    README.md
```

Activate it through DSH's own profile mechanism:

```sh
dsh plugin --profile <profile> add ~/.config/opsx-controller/dsh/opsx-modes
```

or use **Plugins > Add plugin** in DSH Web. The installer never edits
`$DSH_HOME/profiles/*`. Once the bundle is active, select `OPSX Orchestrator`
in the Web mode picker. Supply `PLAN: <path>` for a named plan:

```text
PLAN: docs/plans/example-plan.md
ACCEPTANCE: phase
```

or `START_CHANGE: <slug>` for a standalone already-authored change
(`CHANGE: <slug>` without `PLAN` is the alternate standalone form):

```text
START_CHANGE: example-change
```

Worker presets are used through the orchestrator's fixed delegation tools, not
the picker. The change was tested against DSH `0.2.2-rc.5`; change
`models.toml` and rerun the installer to update baked role models.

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

The eight native OpenCode roles and the nine DSH mode presets are generated
from the canonical bodies in `core/phase-agents/` (the eight native bodies plus
the DSH-only `explore.md`) through their per-client templates. Edit the
canonical bodies/templates and use `python3 scripts/generate-phase-agents.py`;
`--check` detects drift across the OpenCode agents and the DSH bundle.

## Install

The retained global inventory is `~/.local/bin/opsx-validate` and
`~/.local/lib/opsx-controller/plan_validator.py`; project scope retains
`.opsx-controller/{bin/opsx-validate,lib/plan_validator.py}`. Clients whose
agent shells do not include `~/.local/bin` on `PATH`, such as an OpenCode
background server, resolve the installed global entry point directly at
`~/.local/bin/opsx-validate`; the validator's own shim resolves its module
from that location. OpenCode also
retains its eight agents, `opsx-controller` skill, `opsx-plan` command, and
support files. DSH retains its support README, `plan-authoring.md`, and the
generated `opsx-modes/` bundle, with no validator pair.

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
